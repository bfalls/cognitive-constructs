"""Disposable projection. Only this offline builder sees a bounded kernel view."""
from collections import Counter
import json
import sqlite3

from rdflib import Graph
from rdflib.namespace import RDFS, SKOS
from rdflib.util import from_n3

from experiments.e007.bronze import manifest
from experiments.e007.bridge import admit
from experiments.e007.silver import OBO, encode, identity
from experiments.e007.semantics import compare_views

SCHEMA = """
CREATE TABLE release(name TEXT PRIMARY KEY, info TEXT);
CREATE TABLE node(src TEXT, id TEXT, label TEXT, PRIMARY KEY(src,id)) WITHOUT ROWID;
CREATE TABLE lookup(src TEXT, term TEXT, id TEXT, PRIMARY KEY(src,term,id)) WITHOUT ROWID;
CREATE TABLE edge(src TEXT, side TEXT, root TEXT, mode TEXT, other TEXT,
                  PRIMARY KEY(src,side,root,mode,other)) WITHOUT ROWID;
CREATE TABLE detail(src TEXT, root TEXT, tab TEXT, key TEXT, body TEXT,
                    PRIMARY KEY(src,root,tab,key)) WITHOUT ROWID;
CREATE TABLE review(id TEXT PRIMARY KEY, info TEXT);
"""


def node(db, src, key, label, aliases=()):
    db.execute("INSERT INTO node VALUES(?,?,?)", (src, key, label))
    for term in {key, key.split("/")[-1], label, *aliases}:
        db.execute("INSERT OR IGNORE INTO lookup VALUES(?,?,?)", (src, term.casefold(), key))


def edge(db, src, child, parent, mode):
    for side, x, y in (("parents", child, parent), ("children", parent, child)):
        db.execute("INSERT OR IGNORE INTO edge VALUES(?,?,?,?,?)", (src, side, x, mode, y))


def detail(db, src, root, tab, key, record):
    db.execute("INSERT INTO detail VALUES(?,?,?,?,?)", (src, root, tab, key, encode(record)))


def raw_id(term):
    return term[1:-1] if term.startswith("<") else term


def link(atom):
    return [atom.subject, atom.predicate.removeprefix("subclass:")]


def index_view(db, rows, release):
    info = release["manifest"]
    src = info["name"]
    rev = release["id"]
    graph = Graph()
    labels = {}
    names = set()
    for t in rows:
        if t.get("release") != rev:
            continue
        subject, predicate, obj = t["terms"]
        key = raw_id(subject)
        graph.add(tuple(from_n3(x) for x in t["terms"]))
        names.add(key)
        if obj.startswith(("<", "_:")):
            names.add(raw_id(obj))
        if predicate == RDFS.label.n3():
            labels.setdefault(key, []).append(str(from_n3(obj)))
        if predicate in (RDFS.label.n3(), SKOS.definition.n3(), "<" + OBO + "IAO_0000115>"):
            detail(db, src, key, "definitions", t["id"], t)
        detail(db, src, key, "outgoing", t["id"], t)
        if obj.startswith(("<", "_:")):
            detail(db, src, raw_id(obj), "incoming", t["id"], t)
        if t["status"] in ("deferred", "quarantined"):
            detail(db, src, key, t["status"], t["id"], t)
        if t["role"] == "subclass" and t["status"] == "supported":
            edge(db, src, key, t["object"], "direct")
            detail(db, src, key, "evidence", t["id"], t)
    for key in sorted(names):
        options = sorted(labels.get(key, []))
        node(db, src, key, options[0] if options else key.split("/")[-1], options)
    # Independent interpretation for each release, with explicit ground transitivity.
    snapshot = admit(rows, {rev}, transitive=True).history()[-1]
    db.execute("INSERT INTO release VALUES(?,?)",
               (src, encode(dict(info, tick=snapshot.tick, profile="subclass-transitivity-v1"))))
    trace = snapshot.trace
    for claim, paths in trace.warrants.items():
        child, parent = link(claim)
        for route in paths:
            if route.rule:
                rule = route.rule
                edge(db, src, child, parent, "derived")
                detail(db, src, child, "grounds", rule.id, dict(
                    target=parent, rule=rule.id, premises=list(map(link, rule.premises)),
                    depth=trace.depth[claim], status="kernel warrant"))
            else:
                for ref in route.evidence:
                    detail(db, src, child, "grounds", ref, dict(
                        target=parent, evidence=ref, check=trace.checks[ref],
                        status="kernel direct warrant"))
    return graph


def index_silver(db, path):
    with path.open(encoding="utf8") as stream:
        rows = [json.loads(line) for line in stream]
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("duplicate record")
    for r in rows:
        if r["kind"] == "triple" and r["id"] != identity("triple", r["release"], r["terms"]):
            raise ValueError("Silver triple ID mismatch")
    releases = [r for r in rows if r["kind"] == "release"]
    if len(releases) != 2 or {x["manifest"]["name"] for x in releases} != {"bfo", "ro"}:
        raise ValueError("expected both scientific views")
    pins = {e["sha256"]: e for e in manifest()}
    if any(pins.get(r["id"]) != r["manifest"] for r in releases):
        raise ValueError("unexpected release metadata")
    counts = Counter(r["release"] for r in rows if r["kind"] == "triple")
    if counts != {r["id"]: r["triples"] for r in releases}:
        raise ValueError("missing Silver records")
    graphs = {}
    for release in releases:
        graphs[release["manifest"]["name"]] = index_view(db, rows, release)
    for row in rows:
        if row["kind"] == "comparison" and not row["declaration"].endswith("#ObjectProperty"):
            entry = dict(iri=row["entity"], status="unresolved",
                         structural_match=row["same_signature"], annotations_match=row["same_labels"],
                         reason="Silver class signature check only. Named dependencies remain unverified.",
                         authorized=False)
            db.execute("INSERT INTO review VALUES(?,?)", (row["entity"], encode(entry)))
    for left, right, result in compare_views(graphs):
        db.execute("INSERT INTO review VALUES(?,?)", (result["iri"], encode(result)))


def synthetic(db, size):
    """Scientific and synthetic inputs never share a view."""
    src = "synthetic"
    db.execute("INSERT INTO release VALUES(?,?)", (src, encode(dict(
        name=src, release=str(size), sha256=identity("synthetic-star-v1", size)))))
    node(db, src, "root", "Root")
    for i in range(size):
        key = f"n{i:09d}"
        node(db, src, key, "Item " + key)
        edge(db, src, key, "root", "direct")
        detail(db, src, key, "evidence", key, {"fixture": key})


def build(path, *, silver=None, size=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.touch(exist_ok=False)
    db = sqlite3.connect(path)
    try:
        db.executescript(SCHEMA)
        if size is None:
            index_silver(db, silver)
        else:
            synthetic(db, size)
        db.commit()
    except BaseException:
        db.close()
        path.unlink()
        raise
    finally:
        db.close()
