"""Build a local, explicitly addressed Silver extension of an activated scientific registry."""

import json
import re
import subprocess
from collections import defaultdict
from pathlib import Path

from experiments.e007 import bronze, silver
from src.scientific import ScientificView

from .. import sources
from ..science.acquire import check

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
PROFILE = "scientific-silver/metrology/1"
LIMIT = 4 << 20
Q = "http://qudt.org/schema/qudt/"


def read(name):
    return json.loads((HERE / name).read_text())


def build_id():
    files = [
        HERE / f
        for f in (
            "catalog.py",
            "service.py",
            "anchors.json",
            "profile.json",
            "pins.json",
        )
    ]
    files.extend((ROOT / "src/metrology").glob("*.py"))
    return {
        str(f.relative_to(ROOT)): bronze.digest(f.read_bytes()) for f in sorted(files)
    }


def verified(name, raw):
    pin = read("pins.json")[name]
    if (
        len(raw) > LIMIT
        or len(raw) != pin["bytes"]
        or not raw.startswith(b"%PDF-")
        or bronze.digest(raw) != pin["sha256"]
    ):
        raise ValueError("unverified metrology source: " + name)
    return raw


def obtain(store, cache, online=False):
    for name, pin in read("pins.json").items():
        if store.path(pin["sha256"]).exists():
            verified(name, store.read(pin["sha256"]))
            continue
        candidate = Path(cache) / name
        if candidate.is_file():
            if candidate.stat().st_size != pin["bytes"]:
                raise ValueError("wrong metrology size")
            data = candidate.read_bytes()
        elif online:
            data = sources.fetch(pin["url"], pin["bytes"])
        else:
            raise FileNotFoundError(candidate)
        store.put(verified(name, data))


def clauses(store):
    """Require a reviewed clause at a pinned page. Keep the full publisher PDF local."""
    anchors = read("anchors.json")
    for name, pin in sorted(read("pins.json").items()):
        raw = verified(name, store.read(pin["sha256"]))
        pages = (
            subprocess.check_output(
                ["pdftotext", "-layout", "-", "-"], input=raw, timeout=20
            )
            .decode()
            .split(chr(12))
        )
        for term, (doc, ref, page) in anchors.items():
            if doc != name:
                continue
            section = pages[page - 1]
            (match,) = re.finditer("^" + re.escape(ref) + r"(?: |$)", section, re.M)
            yield (
                term,
                dict(
                    artifact=pin["sha256"],
                    clause=ref,
                    page=page,
                    anchor=match.start(),
                    edition=pin["revision"],
                    doi=pin["doi"],
                    page_digest=bronze.digest(section.encode()),
                    role="normative reference",
                ),
            )


def project(store, view):
    """Join publisher roles to controlled interpretations. No observation input channel."""
    profile = read("profile.json")
    terms = dict(clauses(store))
    if terms.keys() != read("anchors.json").keys():
        raise ValueError("missing normative record")
    graph = view.data["sources"]["qudt"]
    statements = view.store.load(graph["statements"])
    selected = {}
    mapped = defaultdict(list)
    for name, (term, expected) in profile["terms"].items():
        iri = Q + name
        matches = [
            (pred, obj)
            for pred, obj in statements[iri]
            if pred.endswith(("#type", "#range"))
            and obj.endswith(("#" + expected + ">", "/" + expected + ">"))
        ]
        ((relation, value),) = matches
        selected[iri] = dict(
            source=graph["source"]["sha256"],
            location=graph["statements"],
            predicate=relation,
            object=value,
            role="schema testimony",
            candidate=term,
            scope="deferred" if name in profile["defer"] else "correspondence only",
        )
        if name not in profile["defer"]:
            mapped[term].append(iri)
    authority = view.data["authority"]
    domains = {}
    for role, scope in profile["domains"].items():
        base = authority["bases"][role]
        iri = view.resolve(role, "kind")
        if not any(r["kind"] == iri and r["eligible"] for r in view.data["judgments"]):
            raise ValueError("no mapping for domain " + role)
        domains[iri] = dict(
            scope=scope, reference=base, source=authority["sources"]["base"]
        )
    if set(profile["interpretation"]) != set(terms):
        raise ValueError("unmapped terminology")
    for term, reading in profile["interpretation"].items():
        terms[term]["interpretation"] = reading
        terms[term]["interpretation_scope"] = profile["scope"]
        terms[term]["execution"] = "deferred" if term in profile["defer"] else "context"
    links = []
    for src, predicates in profile["links"].items():
        for predicate, targets in predicates.items():
            for dest in targets:
                links.append(
                    dict(
                        subject=src,
                        relation=predicate,
                        target=dest,
                        authority="scoped interpretation",
                        dependencies=[terms[x]["artifact"] for x in (src, dest)],
                        locators=[terms[x]["clause"] for x in (src, dest)],
                    )
                )
    rules = {}
    reverse = defaultdict(set)
    methods = build_id()
    for op, rule in profile["rules"].items():
        grounds = {t: terms[t] for t in rule["uses"]}
        ids = sorted({q for t in grounds for q in mapped[t]})
        deps = sorted(
            {v["artifact"] for v in grounds.values()}
            | set(ids)
            | set(authority["sources"].values())
            | {view.key_data, view.key}
        )
        record = dict(
            rule,
            statement_origin="local scoped interpretation",
            status="licensed",
            evidence=grounds,
            publisher_links=ids,
            dependencies=deps,
            scope=profile["scope"],
        )
        record["identity"] = silver.identity("metrology", op, record, methods)
        for key in deps:
            reverse[key].add(record["identity"])
        rules[op] = record
    return dict(
        schema=PROFILE,
        bronze=read("pins.json"),
        claims=terms,
        lexicon=selected,
        links=links,
        domains=domains,
        intervals=profile["intervals"],
        rules=rules,
        deferred=profile["defer"],
        policy=methods,
        dependencies={x: sorted(ids) for x, ids in reverse.items()},
        parent=dict(
            manifest=view.key,
            science=view.key_data,
            event=view.selected["event"],
            registry_sources=view.data["authority"]["sources"],
            qudt=graph["statements"],
        ),
    )


def assemble(store, base, cache, online=False, history=None):
    parent = ScientificView(base, history)
    obtain(store, cache, online)
    silver_key = store.save(project(store, parent))
    parent.guard()
    return dict(silver=silver_key, parent=parent.key, experimental=True)


def verify(store, view, key, replay=False):
    """Verify the existing grant, then either read it or rebuild it without discovery."""
    view.guard()
    doc = store.load(key)
    if (
        doc["schema"] != PROFILE
        or doc["policy"] != build_id()
        or doc["bronze"] != read("pins.json")
    ):
        raise ValueError("unsupported interpretation")
    if (
        doc["parent"]["science"] != view.key_data
        or doc["parent"]["manifest"] != view.key
        or doc["parent"]["event"] != view.selected["event"]
    ):
        raise ValueError("measurement scope changed")
    for name, pin in doc["bronze"].items():
        verified(name, store.read(pin["sha256"]))
    view.store.read(doc["parent"]["qudt"])
    for name in ("base", "si", "qudt"):
        pin = view.data["sources"][name]["source"]
        check(name, view.store.read(pin["sha256"]))
    if replay and project(store, view) != doc:
        raise ValueError("scientific replay mismatch")
    view.guard()
    return doc


def validate(store, base, key, history=None):
    doc = verify(store, ScientificView(base, history), key, replay=True)
    return dict(silver=key, parent=doc["parent"]["manifest"], passed=True)


def derive(store, base, cache, online=False, history=None):
    request = dict(
        cache=str(cache),
        online=online,
        history=history,
        parent=base.active(),
        method=build_id(),
    )

    def run(db, **options):
        if base.active() != options["parent"] or options["method"] != build_id():
            raise ValueError("changed acquisition context")
        return assemble(
            db, base, options["cache"], options["online"], options["history"]
        )

    built = store.execute(request, run)
    receipt = store.execute(
        dict(key=built["silver"], history=history),
        lambda s, key, history: validate(s, base, key, history),
    )
    return receipt


def open_catalog(store, view, proof):
    """The immutable validated run ID selects a child. Parent publication is untouched."""
    receipt = store.one("SELECT result FROM runs WHERE id=? AND state='done'", proof)
    if not receipt:
        raise ValueError("missing metrology receipt")
    receipt = json.loads(receipt[0])
    if (
        receipt.get("passed") is not True
        or receipt.get("parent") != view.key
        or receipt.get("run") != proof
    ):
        raise ValueError("unbound metrology receipt")
    key = receipt["silver"]
    return key, verify(store, view, key)
