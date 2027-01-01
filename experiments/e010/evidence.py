"""Offline, bounded lookup of pinned metrology records and E-009 boundary paths."""

import hashlib
import json
import re
import subprocess
from fractions import Fraction
from pathlib import Path

from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDFS

from experiments.e009.module import PINS, TERMS, extract, silver, source

HERE = Path(__file__).parent
OBO = Namespace(silver.OBO)
Q = Namespace("http://qudt.org/schema/qudt/")
UNIT = Namespace("http://qudt.org/vocab/unit/")
KIND = Namespace("http://qudt.org/vocab/quantitykind/")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(record):
    return digest(json.dumps(record, sort_keys=True, separators=(",", ":")).encode())


def references(directory):
    pins = json.loads((HERE / "pins.json").read_text())
    data = {}
    for name, pin in pins.items():
        raw = (directory / name).read_bytes()
        if digest(raw) != pin["sha256"]:
            raise ValueError(f"unverified source: {name}")
        data[name] = raw

    # Consume only the exact SI base-unit statement and decimal prefix row.
    book = subprocess.check_output(
        ["pdftotext", "-layout", "-", "-"], input=data["english"]
    )
    if b"The metre, symbol m, is the SI unit of length" not in book:
        raise ValueError("missing reference definition")
    page = re.sub(r"<[^>]*>", " ", data["si"].decode())
    (exponent,) = re.findall(r"\bcenti\s+c\s+10\s+([–−-]?\d+)", page)
    prefix = Fraction(10) ** int(re.sub("[–−]", "-", exponent))
    graph = Graph()
    for name in ("Length", "Time", "M", "CentiM"):
        graph.parse(data=data[name], format="turtle")
    vector = graph.value(KIND.Length, Q.hasDimensionVector, any=False)
    if str(vector) != "http://qudt.org/vocab/dimensionvector/A0E0L1I0M0H0T0D0":
        raise ValueError("unverified length dimension")

    def mapping(node):
        ref = graph.value(node, Q.scalingOf, any=False)
        if (
            node == UNIT.M
            and (
                node,
                Q.siExactMatch,
                URIRef("https://si-digital-framework.org/SI/units/metre"),
            )
            in graph
        ):
            ref = node
        return dict(
            kinds=sorted(
                str(k).split("/")[-1] for k in graph.objects(node, Q.hasQuantityKind)
            ),
            vector=str(graph.value(node, Q.hasDimensionVector, any=False)),
            reference=str(ref),
            factor=str(graph.value(node, Q.conversionMultiplier, any=False)),
            ancestry=["SI"],
            location=str(node),
        )

    if (
        UNIT.CentiM,
        Q.prefix,
        URIRef("http://qudt.org/vocab/prefix/Centi"),
    ) not in graph:
        raise ValueError("prefix mismatch")
    time_vector = graph.value(KIND.Time, Q.hasDimensionVector, any=False)
    if str(time_vector).split("/")[-1] != "A0E0L0I0M0H0T1D0":
        raise ValueError("unverified time control")
    return dict(
        time_vector=str(time_vector),
        pins=pins,
        kind="Length",
        vector=str(vector),
        reference=str(UNIT.M),
        si=str(prefix),
        m=mapping(UNIT.M),
        cm=mapping(UNIT.CentiM),
    )


def projection(entry, raw):
    graph = source(entry, raw)
    part, _, _ = extract(graph)
    unit = TERMS["centimetre"]
    prefix = OBO.UO_0000298
    paths = []
    for node in part.subjects(OWL.someValuesFrom, prefix):
        if (node, OWL.onProperty, OBO.has_prefix) not in part:
            continue
        if (unit, RDFS.subClassOf, node) in part:
            paths.append("subClassOf")
        for eq in part.objects(unit, OWL.equivalentClass):
            for head in part.objects(eq, OWL.intersectionOf):
                if node in part.items(head):
                    paths.append("equivalentClass/intersectionOf")
    literal = graph.value(prefix, OBO.IAO_0000115, any=False)
    return dict(
        release=entry["release"],
        source=entry["sha256"],
        url=entry["url"],
        paths=sorted(paths),
        literal=str(literal) if literal else None,
        location=[str(unit), str(OBO.has_prefix), str(prefix), str(OBO.IAO_0000115)],
    )


def publisher_views(root):
    for entry in PINS:
        raw = (root / "objects" / entry["sha256"]).read_bytes()
        yield projection(entry, raw)


def bind(ref, record):
    """Correspondences limited to the pinned length study."""
    return dict(
        ref["cm"],
        publisher=record,
        path_release=record["release"],
        si=ref["si"],
        norm=ref["si"],
        pins=ref["pins"],
        revision=record["release"],
    )


def approved_base(ref):
    from .review import View

    view = View(ref)
    view.stage(
        "m", dict(ref["m"], norm=str(Fraction(1)), pins=ref["pins"], revision="SI9")
    )
    if view.evaluate("m") != "accepted":
        raise ValueError("reference relationship failed")
    return view
