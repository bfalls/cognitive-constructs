"""Closed publisher adapters. Original named rows never become warrants directly."""

import json
import re
from collections import defaultdict
from fractions import Fraction
from html import unescape
from itertools import product

from rdflib import BNode, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SKOS

from experiments.e007 import silver
from experiments.e009.module import TERMS, Module, extract, source
from src.restrictions import boundary_definition

from .acquire import HERE, LOCK
from .rules import evaluate

Q = Namespace("http://qudt.org/schema/qudt/")
VOC = "http://qudt.org/vocab/"
K = Namespace(VOC + "quantitykind/")
BASE = Namespace(silver.OBO)
PROFILE = json.loads((HERE / "policy.json").read_text())
LANGUAGE = json.loads((HERE.parents[1] / "e010/readings.json").read_text())


def table(raw):
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", raw.decode(), re.S):
        yield " ".join(unescape(re.sub("<[^>]*>", " ", row)).split())


def normative(store):
    def page(k):
        return store.read(LOCK[k]["sha256"])

    scales = {}
    for row in table(page("si")):
        m = re.fullmatch(r"(\w+) (\S+) 10 ([–−-]?\d+)", row)
        if m:
            name, sym, exponent = m.groups()
            scales[name] = dict(
                symbol=sym,
                factor=str(Fraction(10) ** int(re.sub("[–−]", "-", exponent))),
                row=row,
            )
    bases = {}
    for row in table(page("base")):
        for label, (kind, vector) in PROFILE["vectors"].items():
            if row.startswith(label + " "):
                if kind in bases:
                    raise ValueError("duplicate SI base")
                name, sym = row.split()[-2:]
                bases[kind] = dict(
                    label=label, name=name, symbol=sym, vector=vector, row=row
                )
    if len(bases) != len(PROFILE["vectors"]) or len(scales) != 24:
        raise ValueError("incomplete SI tables")
    return dict(
        bases=bases,
        prefixes=scales,
        sources={n: LOCK[n]["sha256"] for n in ("base", "si")},
    )


def inventory(store, graph, entry, records):
    """Lossless named statements with their source, anonymous context retained in Bronze."""
    release = entry["sha256"]
    statements = defaultdict(list)
    boundary = 0
    for s, p, o in graph:
        if isinstance(s, BNode) or isinstance(o, BNode):
            boundary += 1
            continue
        statements[str(s)].append([str(p), o.n3()])
    # RDF iteration is unordered. Order every downstream projection, including
    # multi-valued descriptions, by the same source-local statement ordering.
    for values in statements.values():
        values.sort()
    raw = store.save(statements)
    named = sum(map(len, statements.values()))
    if named + boundary != len(graph):
        raise ValueError("testimony accounting")
    for subject in statements:
        node = URIRef(subject)
        types = set(graph.objects(node, RDF.type))
        roles = []
        for typ, role in (
            (OWL.Class, "class"),
            (RDFS.Class, "class"),
            (OWL.NamedIndividual, "individual"),
            (Q.Unit, "unit"),
            (Q.QuantityKind, "kind"),
            (Q.Prefix, "prefix"),
            (Q.QuantityKindDimensionVector, "dimension"),
        ):
            if typ in types:
                roles.append(role)
        labels = sorted(
            set(
                str(x)
                for p in (RDFS.label, SKOS.altLabel, Q.symbol)
                for x in graph.objects(node, p)
            )
        )
        obsolete = any(
            str(x).lower() in ("true", "1") for x in graph.objects(node, OWL.deprecated)
        )
        records.setdefault(subject, []).append(
            dict(
                source=release,
                roles=sorted(set(roles)) or ["concept"],
                description=[
                    v
                    for prop, v in statements[subject]
                    if prop.endswith(
                        (
                            "/description",
                            "#definition",
                            "/definition",
                            "/IAO_0000115",
                            "#comment",
                        )
                    )
                ],
                aliases=labels,
                status="deprecated" if obsolete else "reported",
            )
        )
    return dict(
        statement_default="deferred",
        statements=raw,
        source=entry,
        coverage=dict(named=named, anonymous_deferred=boundary, triples=len(graph)),
    )


def units(graph, concepts):
    def one(node, p):
        values = sorted(set(map(str, graph.objects(node, p))))
        return values[0] if len(values) == 1 else None

    def fields(node):
        return dict(
            scientific=one(node, Q.conversionMultiplierSN),
            vector=one(node, Q.hasDimensionVector),
            symbol=one(node, Q.symbol),
            kinds=sorted(map(str, graph.objects(node, Q.hasQuantityKind))),
            factor=one(node, Q.conversionMultiplier),
            prefix=one(node, Q.prefix),
            parent=one(node, Q.scalingOf),
            offset=one(node, Q.conversionOffset),
            match=one(node, Q.siExactMatch),
            deprecated=any(r["status"] == "deprecated" for r in concepts[str(node)]),
            flags=sorted(
                str(p)
                for p in graph.predicates(node)
                if any(
                    t in str(p).lower()
                    for t in (
                        "logarithm",
                        "offset",
                        "expression",
                        "factorunit",
                        "conversionfunction",
                    )
                )
            ),
            multiple=sorted(
                str(p)
                for p in (
                    Q.hasDimensionVector,
                    Q.symbol,
                    Q.conversionMultiplier,
                    Q.scalingOf,
                    Q.prefix,
                    Q.conversionOffset,
                    Q.conversionMultiplierSN,
                    Q.prefixMultiplier,
                )
                if len(set(graph.objects(node, p))) > 1
            ),
        )

    result = {}
    for role, typ in (
        ("unit", Q.Unit),
        ("kind", Q.QuantityKind),
        ("dimension", Q.QuantityKindDimensionVector),
        ("prefix", Q.Prefix),
    ):
        for node in sorted(set(graph.subjects(RDF.type, typ)), key=str):
            if not isinstance(node, URIRef):
                continue
            row = fields(node)
            if role == "prefix":
                row.update(
                    factor=one(node, Q.prefixMultiplier),
                    decimal=(node, RDF.type, Q.DecimalPrefix) in graph,
                )
            if role == "dimension":
                row["axes"] = {
                    str(p).split("dimensionExponentFor")[-1]: str(v)
                    for p, v in sorted(graph.predicate_objects(node))
                    if "dimensionExponentFor" in str(p)
                }
            result[str(node)] = dict(row, role=role, source=LOCK["qudt"]["sha256"])
    return result


def boundary(entry, graph):
    """Recheck the E-009 finite view and join exactly one external definition."""
    part, _, _ = extract(graph)
    module = Module(entry, graph)
    view = module.view()
    outcomes = {
        a + ">" + b: view.evaluate(module.query(a, b)).judgment
        for a, b in product(TERMS, repeat=2)
    }
    spec = PROFILE["correspondence"]
    unit = TERMS[spec["class"]]
    prefix = URIRef(str(unit).rsplit("_", 1)[0] + "_" + spec["prefix_term"])
    prop, definition = BASE[spec["predicate"]], BASE[spec["definition"]]
    paths, literal = boundary_definition(part, graph, unit, prefix, prop, definition)
    return dict(
        unit=str(unit),
        prefix=str(prefix),
        definition=str(definition),
        paths=sorted(paths),
        predicate=str(prop),
        literal=str(literal),
        reading=LANGUAGE.get(str(literal)),
        release=entry["release"],
        source=entry["sha256"],
        scope=entry["scope"],
        matrix=outcomes,
        roles=module.inventory()["roles"],
    )


def compile_science(store, entry, closure, versions):
    concepts = {}
    sources = {}
    records = {}
    for name, pin, graph in closure:
        sources[name] = inventory(store, graph, pin, concepts)
        if name == "qudt":
            records = units(graph, concepts)
            role_totals = {
                role: sum(
                    1
                    for uri in set(graph.subjects(RDF.type, t))
                    if isinstance(uri, URIRef)
                )
                for t, role in [
                    (Q.Unit, "unit"),
                    (Q.QuantityKind, "kind"),
                    (Q.QuantityKindDimensionVector, "dimension"),
                    (Q.Prefix, "prefix"),
                ]
            }
            if any(
                sum(row["role"] == k for row in records.values()) != n
                for k, n in role_totals.items()
            ):
                raise ValueError("ambiguous or omitted vocabulary roles")
    raw = store.read(entry["sha256"])
    g = source(entry, raw)
    sources["projection"] = inventory(store, g, entry, concepts)
    definition = boundary(entry, g)
    si = normative(store)
    # Changes to publisher interpretations invalidate only their scoped uses.
    definition["method"] = silver.identity(
        "interpretation",
        {
            k: v
            for k, v in versions.items()
            if "/e009/" in k or "/e010/" in k or k.endswith("restrictions.py")
        },
    )
    mapping = silver.identity(
        "adapter",
        {
            k: v
            for k, v in versions.items()
            if k.endswith(("rules.py", "adapters.py", "policy.json"))
        },
    )
    judgments = evaluate(records, si, definition, dict(PROFILE, mapping=mapping))
    # Separate use-based judgments from testimony. A record can be in several views.
    mapped = {row["subject"] for row in judgments}
    by_input = defaultdict(list)
    for row in judgments:
        for evidence in row["dependencies"]:
            by_input[evidence].append(row["id"])
    for node, r in records.items():
        r["uses"] = sorted(by_input[node])
        r["evaluation"] = "scoped" if node in mapped or r["uses"] else "deferred"
    if mapped != {name for name, item in records.items() if item["role"] == "unit"}:
        raise ValueError("unaccounted unit")
    for name, entry in LOCK.items():
        if name not in sources:
            sources[name] = dict(
                source=entry,
                coverage=dict(bytes=entry["bytes"]),
                statement_default="evidence" if name in ("base", "si") else "container",
            )
    return dict(
        schema="scientific-silver/1",
        view=definition["source"],
        concepts=concepts,
        sources=sources,
        records=records,
        authority=si,
        interpretation=PROFILE,
        boundary=definition,
        judgments=judgments,
        coverage={s["source"]["sha256"]: s["coverage"] for s in sources.values()},
    )
