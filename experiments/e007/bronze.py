"""Acquire pinned RDF/XML bytes. Never resolve imports via the RDF parser."""
import hashlib
import json
import os
from pathlib import Path
import tempfile
from urllib.request import urlopen

DEFAULT = Path(__file__).with_name("manifest.json")
LIMIT = 2 * 1024 * 1024


def digest(data):
    return hashlib.sha256(data).hexdigest()


def manifest(path=DEFAULT):
    data = json.loads(path.read_text(encoding="utf-8"))
    return validate_manifest(data)


def validate_manifest(data):
    """Check an in-memory lock using the same contract as a file."""
    if data["schema"] != 1 or not data["sources"]:
        raise ValueError("unsupported or empty manifest")
    seen = set()
    for entry in data["sources"]:
        for field in ("name", "ontology", "version", "sha256", "license", "release",
                      "commit", "url", "attribution"):
            if not isinstance(entry[field], str) or not entry[field]:
                raise ValueError(field)
        key = entry["sha256"]
        if (len(key) != 64 or any(c not in "0123456789abcdef" for c in key)
                or not entry["url"].startswith("https://") or entry["format"] != "xml"
                or entry["name"] in seen):
            raise ValueError("invalid pin")
        if (entry["commit"] not in entry["url"].split("/")
                or type(entry["imports"]) is not list
                or not all(isinstance(x, str) and x for x in entry["imports"])
                or len(set(entry["imports"])) != len(entry["imports"])):
            raise ValueError("invalid release URL or imports")
        seen.add(entry["name"])
    return data["sources"]


def verify(entry, data):
    if len(data) > LIMIT or digest(data) != entry["sha256"]:
        raise ValueError("size or digest mismatch: " + entry["name"])


def acquire(root, entries, online=False):
    """Return verified bytes. Existing objects are never repaired in place."""
    result = []
    for entry in entries:
        target = root / entry["sha256"]
        if online and not target.exists():
            with urlopen(entry["url"], timeout=25) as response:
                payload = response.read(LIMIT + 1)
            verify(entry, payload)
            root.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=root) as tmp:
                tmp.write(payload)
                tmp.flush()
                os.fchmod(tmp.fileno(), 0o444)
                try:
                    os.link(tmp.name, target)
                except FileExistsError:
                    pass
        with target.open("rb") as handle:
            data = handle.read(LIMIT + 1)
        verify(entry, data)
        result.append((entry, data))
    return result
