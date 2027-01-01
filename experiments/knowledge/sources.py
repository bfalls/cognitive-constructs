"""Publisher discovery, explicit immutable selection and offline lock checking."""

from datetime import datetime
from hashlib import sha1
import json
from pathlib import Path
import re
from urllib.parse import quote
from urllib.request import urlopen

from rdflib import URIRef
from rdflib.namespace import OWL, RDF, DCTERMS

from experiments.e007 import bronze, silver

DEFAULT = Path(__file__).with_name("sources.json")


def fetch(url, limit=bronze.LIMIT):
    if not url.startswith("https://"):
        raise ValueError("HTTPS required")
    with urlopen(url, timeout=30) as response:
        if not response.geturl().startswith("https://"):
            raise ValueError("insecure redirect")
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError("response exceeds byte limit")
    return data


def api(repo, path):
    return json.loads(fetch("https://api.github.com/repos/" + repo + "/" + path))


def inventory(source):
    repo = source["repo"]
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
        raise ValueError("expected GitHub owner/repository")
    result = {}
    page = 1
    refs = {}
    while True:
        batch = api(repo, f"releases?per_page=100&page={page}")
        for item in batch:
            if item["draft"]:
                continue
            tag = item["tag_name"]
            if tag in result:
                raise ValueError("duplicate tag during pagination, repeat scan")
            if len(batch) > 8 and not refs:
                refs = {
                    r["ref"]: r["object"] for r in api(repo, "git/matching-refs/tags/")
                }
            ref = refs.get("refs/tags/" + tag)
            revision = (
                ref["sha"]
                if ref and ref["type"] == "commit"
                else api(repo, "commits/" + quote(tag, safe=""))["sha"]
            )
            if not re.fullmatch("[a-f0-9]{40}", revision):
                raise ValueError("unresolved commit")
            assets = {
                a["name"]: dict(url=a["browser_download_url"], checksum=a.get("digest"))
                for a in item["assets"]
            }
            result[tag] = dict(
                commit=revision,
                published=item["published_at"],
                preview=item["prerelease"],
                assets=assets,
            )
        if len(batch) < 100:
            return dict(config=source, releases=result)
        page += 1


def latest(store, source):
    row = store.one(
        "SELECT inventory FROM discoveries WHERE source=? ORDER BY seq DESC LIMIT 1",
        source,
    )
    if not row:
        raise ValueError("discover " + source + " first")
    return store.load(row[0])


def discover(store, name, config):
    receipt = store.one(
        "SELECT inventory FROM discoveries WHERE run=? AND source=?", store.run, name
    )
    if receipt:
        snapshot = store.load(receipt[0])
    else:
        snapshot = inventory(config)
    key = store.save(snapshot)
    with store.transaction():
        prior = store.one(
            "SELECT inventory FROM discoveries WHERE source=? ORDER BY seq DESC LIMIT 1",
            name,
        )
        old = store.load(prior[0])["releases"] if prior else {}
        new = snapshot["releases"]
        if not receipt:
            store.db.execute(
                "INSERT INTO discoveries VALUES(NULL,?,?,?,CURRENT_TIMESTAMP)",
                (name, key, store.run),
            )
    return dict(
        inventory=key,
        added=sorted(new.keys() - old.keys()),
        missing=sorted(old.keys() - new.keys()),
        changed=sorted(t for t in old.keys() & new.keys() if old[t] != new[t]),
    )


def releases(store, source):
    snap = latest(store, source)
    dates = sorted(
        datetime.fromisoformat(r["published"])
        for r in snap["releases"].values()
        if not r["preview"]
    )
    return dict(
        **snap,
        intervals_days=[
            round((b - a).total_seconds() / 86400, 3) for a, b in zip(dates, dates[1:])
        ],
        pins=store.rows("SELECT * FROM pins WHERE source=?", source),
    )


def single(values, field):
    if len(values) != 1:
        raise ValueError("expected one " + field)
    return str(next(iter(values)))


def header(data, url):
    graph = silver.read_graph({"url": url}, data)
    iri = URIRef(single(set(graph.subjects(RDF.type, OWL.Ontology)), "ontology"))
    licenses = set(graph.objects(iri, DCTERMS.license)) | set(
        graph.objects(iri, URIRef("http://purl.org/dc/elements/1.1/license"))
    )
    imports = sorted(str(x) for x in graph.objects(iri, OWL.imports))
    if any(
        s != iri or not isinstance(o, URIRef)
        for s, o in graph.subject_objects(OWL.imports)
    ):
        raise ValueError("unsupported import statement")
    return dict(
        ontology=str(iri),
        version=single(set(graph.objects(iri, OWL.versionIRI)), "version"),
        license=single(licenses, "license") if licenses else None,
        imports=imports,
    )


def pinned(store, source, tag, variant):
    row = store.one(
        "SELECT lock FROM pins WHERE source=? AND tag=? AND variant=?",
        source,
        tag,
        variant,
    )
    if not row:
        raise ValueError("acquire the exact variant first")
    return store.load(row[0])


def selected_commit(store, source, tag, variant):
    existing = store.one(
        "SELECT lock FROM pins WHERE source=? AND tag=? AND variant=?",
        source,
        tag,
        variant,
    )
    if existing:
        return store.load(existing[0])["commit"]
    return latest(store, source)["releases"][tag]["commit"]


def acquire_release(store, source, tag, variant, expected=None, revision=None):
    existing = store.one(
        "SELECT lock FROM pins WHERE source=? AND tag=? AND variant=?",
        source,
        tag,
        variant,
    )
    if existing:
        entry = store.load(existing[0])
        if revision and entry["commit"] != revision:
            raise ValueError("another commit already occupies this pin")
        if expected and entry["sha256"] != expected:
            raise ValueError("existing pin differs")
        verify_release(store, entry)
        return dict(lock=existing[0], artifact=entry)
    snap = latest(store, source)
    cfg = snap["config"]
    release = snap["releases"][tag]
    commit = release["commit"]
    if revision and revision != commit:
        raise ValueError("discovered revision changed during retry")
    path = cfg["variants"][variant]
    if ".." in path.split("/") or not re.fullmatch(r"[\w./-]+", path):
        raise ValueError("invalid variant path")
    options = variants(store, source, tag)
    if options["commit"] != commit:
        raise ValueError("discovery advanced during selection")
    if variant not in options["available"]:
        raise ValueError("file absent at selected commit")
    blob = options["available"][variant]["blob"]
    url = f"https://raw.githubusercontent.com/{cfg['repo']}/{commit}/{path}"
    data = fetch(url)
    entry = dict(
        name=source,
        release=tag,
        variant=variant,
        commit=commit,
        url=url,
        sha256=bronze.digest(data),
        attribution=cfg["credit"],
        git_blob=blob,
        published=release["published"],
        format=path.rsplit(".", 1)[-1],
    )
    if expected and entry["sha256"] != expected:
        raise ValueError("reviewed digest mismatch")
    check_blob(entry, data)
    if path.endswith(".owl"):
        entry.update(header(data, url), format="xml")
    else:
        entry.update(license=None, imports=None)
    entry["scope"] = "review-only" if entry["license"] else "restricted-local-review"
    store.put(data)
    return register(store, entry)


def register(store, entry):
    source, tag, variant = entry["name"], entry["release"], entry["variant"]
    key = store.save(entry)
    with store.transaction():
        store.db.execute(
            "INSERT OR IGNORE INTO pins VALUES(?,?,?,?,?)",
            (source, tag, variant, key, store.run),
        )
        if pinned(store, source, tag, variant) != entry:
            raise ValueError("conflicting acquisition")
    return dict(lock=key, artifact=entry)


def historical(store, tag, online):
    """Offline E-008 selection. Trust the reviewed repository pins, never a moving tag."""
    pins = json.loads(DEFAULT.with_name("uo-review.json").read_text())
    (entry,) = [e for e in pins if e["release"] == tag]
    key = entry["sha256"]
    if online and not store.path(key).exists():
        data = fetch(entry["url"])
        check_blob(entry, data)
        store.put(data)
    verify_release(store, entry)
    return register(store, entry)


def check_blob(entry, data):
    bronze.verify(entry, data)
    # Git publisher tree uses Git blob framing. Local object identity is SHA-256.
    if sha1(b"blob %d\0" % len(data) + data).hexdigest() != entry["git_blob"]:
        raise ValueError("publisher blob mismatch")


def verify_release(store, entry):
    data = store.read(entry["sha256"])
    check_blob(entry, data)
    if entry["format"] != "xml":
        return dict(verified_bytes=True, closure="unchecked")
    if any(entry[k] != v for k, v in header(data, entry["url"]).items()):
        raise ValueError("header drift")
    return dict(
        verified_bytes=True,
        closure="requires lock" if entry["imports"] else "complete",
        scope=entry["scope"],
    )


def verify_lock(store, path, online=False, cache=None, expected=None):
    raw = Path(path).read_bytes()
    if expected and bronze.digest(raw) != expected:
        raise ValueError("input changed since request")
    entries = bronze.validate_manifest(json.loads(raw))
    return acquire_closure(store, entries, online, cache)


def acquire_closure(store, entries, online=False, cache=None):
    bronze.validate_manifest(dict(schema=1, sources=entries))
    for entry in entries:
        key = entry["sha256"]
        target = store.path(key)
        if not target.exists() and cache:
            try:
                _, data = bronze.acquire(Path(cache), [entry])[0]
                store.put(data)
            except FileNotFoundError:
                pass
        if not target.exists() and online:
            data = fetch(entry["url"])
            bronze.verify(entry, data)
            store.put(data)
        bronze.verify(entry, store.read(key))
    list(silver.closure(inputs(store, entries)))
    return dict(
        lock=store.save(dict(schema=1, sources=entries)), artifacts=len(entries)
    )


def inputs(store, entries):
    return [(e, store.read(e["sha256"])) for e in entries]


def combine(store, pins):
    entries = []
    for key in pins:
        item = store.load(key)
        verify_release(store, item)
        if not item["license"] or item["format"] != "xml":
            raise ValueError("license and RDF/XML profile required")
        entries.append(item)
    return acquire_closure(store, sorted(entries, key=lambda e: e["name"]))


def variants(store, source, tag):
    snap = latest(store, source)
    config = snap["config"]
    release = snap["releases"][tag]
    commit = release["commit"]
    listing = api(config["repo"], f"git/trees/{commit}?recursive=1")
    if listing["truncated"]:
        raise ValueError("incomplete tree")
    available = {}
    for alias, path in config["variants"].items():
        matches = [
            item
            for item in listing["tree"]
            if item["path"] == path and item["type"] == "blob"
        ]
        if matches:
            (item,) = matches
            available[alias] = dict(path=path, blob=item["sha"], bytes=item.get("size"))
    return dict(
        available=available,
        attachments=release["assets"],
        commit=commit,
        missing=sorted(config["variants"].keys() - available.keys()),
    )
