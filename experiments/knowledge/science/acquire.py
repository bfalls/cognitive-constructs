"""Review a pinned publisher closure into the existing immutable object store."""

import json
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from rdflib import Graph
from rdflib.namespace import OWL, RDF

from experiments.e007 import bronze


from .. import sources

HERE = Path(__file__).parent
ARCHIVE = "qudt.zip"
PINS = json.loads((HERE.parent / "uo-review.json").read_text())
LOCK = json.loads((HERE / "pins.json").read_text())
ARCHIVE_LIMIT = 12 << 20
COMBINED_LIMIT = 7 << 20
TRIPLES = 150000
CLOSURE = 200000


def check(name, data):
    pin = LOCK[name]
    limit = (
        ARCHIVE_LIMIT
        if name == ARCHIVE
        else COMBINED_LIMIT
        if name == "qudt"
        else bronze.LIMIT
    )
    if (
        len(data) > limit
        or len(data) != pin["bytes"]
        or bronze.digest(data) != pin["sha256"]
    ):
        raise ValueError("scientific pin mismatch: " + name)
    if "git_blob" in pin:
        sources.check_blob(pin, data)
    if name == ARCHIVE and pin["publisher_digest"] != "sha256:" + pin["sha256"]:
        raise ValueError("publisher digest mismatch")
    return data


def acquire(store, cache, prior, online=False):
    """Do not unlatch the review-only UO controls or change the current event."""
    for name, entry in LOCK.items():
        if name == "qudt":
            continue
        if store.path(entry["sha256"]).exists():
            check(name, store.read(entry["sha256"]))
            continue
        path = cache / name
        if path.is_file():
            if path.stat().st_size != entry["bytes"]:
                raise ValueError("scientific input length changed: " + name)
            raw = path.read_bytes()
        elif online:
            raw = sources.fetch(entry["url"], entry["bytes"])
        else:
            raise FileNotFoundError(path)
        store.put(check(name, raw))
    with ZipFile(BytesIO(store.read(LOCK[ARCHIVE]["sha256"]))) as archive:
        member = LOCK["qudt"]["member"]
        (info,) = [z for z in archive.infolist() if z.filename == member]
        if info.file_size != LOCK["qudt"]["bytes"]:
            raise ValueError("archive member drift")
        store.put(check("qudt", archive.read(info)))
    for entry in PINS:
        key = entry["sha256"]
        if not store.path(key).exists():
            data = (prior / "objects" / key).read_bytes()
            sources.check_blob(entry, data)
            store.put(data)
        sources.verify_release(store, entry)
    return store.save(LOCK)


def verify(store, spec):
    if spec["schema"] != 2 or store.load(spec["catalog"]) != LOCK:
        raise ValueError("unreviewed scientific lock")
    if spec["unit_view"] not in PINS:
        raise ValueError("unknown publisher view")
    for name, entry in LOCK.items():
        check(name, store.read(entry["sha256"]))
    sources.verify_release(store, spec["unit_view"])


def graphs(store):
    imports = set()
    provided = set()
    total = 0
    for name, entry in LOCK.items():
        if "format" not in entry:
            continue
        raw = check(name, store.read(entry["sha256"]))
        if b"<!DOCTYPE" in raw.upper():
            raise ValueError("DTD outside profile")
        g = Graph().parse(data=raw, format=entry["format"], publicID=entry["url"])
        headers = sorted(map(str, g.subjects(RDF.type, OWL.Ontology)))
        direct = sorted(map(str, g.objects(None, OWL.imports)))
        versions = sorted(map(str, g.objects(None, OWL.versionIRI)))
        total += len(g)
        if len(g) != entry["triples"] or len(g) > TRIPLES or total > CLOSURE:
            raise ValueError("graph inventory drift")
        if (headers, direct, versions) != (
            entry["ontology"],
            entry["imports"],
            entry["version"],
        ):
            raise ValueError("source header mismatch: " + name)
        imports.update(direct)
        provided.update(headers + versions)
        yield name, entry, g
    if imports - provided:
        raise ValueError("unresolved imports " + str(sorted(imports - provided)))
