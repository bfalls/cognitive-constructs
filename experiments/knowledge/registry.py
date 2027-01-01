"""Local append-only facts and a single transactional activation authority."""

from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import re
import sqlite3
import tempfile
from uuid import uuid4

from experiments.e007.bronze import digest
from experiments.e007.silver import encode

SCHEMA = """
CREATE TABLE IF NOT EXISTS runs(
 id TEXT PRIMARY KEY, request TEXT, state TEXT, started TEXT DEFAULT CURRENT_TIMESTAMP,
 finished TEXT, result TEXT);
CREATE TABLE IF NOT EXISTS attempts(
 seq INTEGER PRIMARY KEY, run TEXT, state TEXT, detail TEXT, at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS discoveries(
 seq INTEGER PRIMARY KEY, source TEXT, inventory TEXT, run TEXT, at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS pins(
 source TEXT, tag TEXT, variant TEXT, lock TEXT, run TEXT, PRIMARY KEY(source,tag,variant));
CREATE TABLE IF NOT EXISTS candidates(
 name TEXT PRIMARY KEY, manifest TEXT UNIQUE, run TEXT);
CREATE TABLE IF NOT EXISTS validations(
 run TEXT PRIMARY KEY, manifest TEXT, expected INTEGER, passed INTEGER, report TEXT,
 at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS events(
 seq INTEGER PRIMARY KEY, run TEXT UNIQUE, action TEXT, manifest TEXT, predecessor INTEGER,
 validation TEXT, reason TEXT, at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS revoked(
 manifest TEXT PRIMARY KEY, reason TEXT, run TEXT, at TEXT DEFAULT CURRENT_TIMESTAMP);
"""


class Registry:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.objects = self.root / "objects"
        self.staging = self.root / "staging"
        self.locks = self.root / "locks"
        for directory in (self.objects, self.staging, self.locks):
            directory.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.root / "history.sqlite", timeout=30)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA synchronous=FULL")
        self.db.executescript(SCHEMA)

    def one(self, sql, *args):
        return self.db.execute(sql, args).fetchone()

    def rows(self, sql, *args):
        return [dict(r) for r in self.db.execute(sql, args)]

    @contextmanager
    def transaction(self):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            yield

    def path(self, key):
        if not re.fullmatch("[0-9a-f]{64}", key):
            raise ValueError("invalid object digest")
        return self.objects / key

    def read(self, key):
        path = self.path(key)
        if path.is_symlink() or digest(data := path.read_bytes()) != key:
            raise ValueError("corrupt object " + key)
        return data

    def put(self, data):
        key = digest(data)
        path = self.path(key)
        if not path.exists():
            with tempfile.NamedTemporaryFile(dir=self.stage) as tmp:
                tmp.write(data)
                tmp.flush()
                os.fchmod(tmp.fileno(), 0o444)
                os.fsync(tmp.fileno())
                try:
                    os.link(tmp.name, path)
                except FileExistsError:
                    pass
                fd = os.open(self.objects, os.O_RDONLY)
                try:
                    os.fsync(fd)
                finally:
                    os.close(fd)
        self.read(key)
        return key

    def restore(self, key, backup):
        """Restore exactly the reviewed bytes, keeping any damaged copy for analysis."""
        target = self.path(key)
        source = Path(backup)
        if source.is_symlink() or not source.is_file():
            raise ValueError("a regular backup file is required")
        data = source.read_bytes()
        if digest(data) != key:
            raise ValueError("backup digest mismatch")
        with self.transaction():
            if target.is_symlink():
                raise ValueError("unexpected symbolic link")
            if target.exists() and digest(target.read_bytes()) != key:
                quarantine = self.root / "quarantine"
                quarantine.mkdir(exist_ok=True)
                os.rename(target, quarantine / (key + "." + self.run))
            self.put(data)
        return dict(restored=key)

    def save(self, obj):
        return self.put(encode(obj).encode())

    def load(self, key):
        return json.loads(self.read(key))

    def current(self):
        row = self.one("SELECT MAX(seq) FROM events")
        return row[0] or 0

    def resolve(self, name):
        row = self.one(
            "SELECT manifest FROM candidates WHERE name=? OR manifest=?", name, name
        )
        if not row:
            raise ValueError("unknown baseline " + name)
        return row[0]

    def active(self):
        row = self.one("SELECT * FROM events ORDER BY seq DESC LIMIT 1")
        if not row:
            return dict(event=0, active=None)
        key = row["manifest"]
        return dict(
            event=row["seq"],
            active=key,
            revoked=bool(self.one("SELECT 1 FROM revoked WHERE manifest=?", key)),
        )

    @contextmanager
    def lease(self, run):
        if not re.fullmatch("[a-zA-Z0-9_-]{1,80}", run):
            raise ValueError("invalid run ID")
        with (self.locks / run).open("a") as f:
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise ValueError("run still in progress") from None
            yield

    def transition(self, state, detail):
        self.db.execute(
            "UPDATE runs SET state=?, result=?, finished=CURRENT_TIMESTAMP WHERE id=?",
            (state, encode(detail), self.run),
        )
        self.db.execute(
            "INSERT INTO attempts(run,state,detail) VALUES(?,?,?)",
            (self.run, state, encode(detail)),
        )

    def execute(self, request, handler, run=None):
        self.run = run or uuid4().hex
        with self.lease(self.run):
            with self.transaction():
                row = self.one("SELECT * FROM runs WHERE id=?", self.run)
                if row:
                    if request is not None and encode(request) != row["request"]:
                        raise ValueError("retry parameters differ")
                    if row["state"] == "done":
                        return json.loads(row["result"])
                    request = json.loads(row["request"])
                elif request is None:
                    raise ValueError("unknown run")
                else:
                    self.db.execute(
                        "INSERT INTO runs(id,request) VALUES(?,?)",
                        (self.run, encode(request)),
                    )
                self.transition("running", request)
                self.db.execute("UPDATE runs SET finished=NULL WHERE id=?", (self.run,))
            self.stage = self.staging / self.run
            try:
                self.stage.mkdir(exist_ok=True)
                result = dict(handler(self, **request), run=self.run)
                if not any(self.stage.iterdir()):
                    self.stage.rmdir()
                with self.transaction():
                    self.transition("done", result)
                return result
            except Exception as exc:
                with self.transaction():
                    self.transition("failed", str(exc))
                raise

    def cleanup(self, run):
        with self.lease(run):
            row = self.one("SELECT state FROM runs WHERE id=?", run)
            if not row:
                raise ValueError("unknown run")
            with self.transaction():
                if row[0] == "running":
                    self.run = run
                    self.transition("interrupted", "released process lock")
            folder = self.staging / run
            if folder.exists():
                for file in folder.iterdir():
                    file.unlink()
                folder.rmdir()
            return dict(cleaned=run)
