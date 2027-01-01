"""Bounded UO class review. Read verified publisher graphs without loading a baseline."""

import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from rdflib import BNode, Graph, URIRef
from rdflib.compare import to_canonical_graph
from rdflib.namespace import OWL, RDF, RDFS

from experiments.e007 import bridge, semantics, silver
from experiments.knowledge import sources

HERE = Path(__file__).parent
PLAN = json.loads((HERE / "module.json").read_text())
PINS = json.loads((HERE / PLAN["pins"]).read_text())
TERMS = {
    name: URIRef(PLAN["namespace"] + suffix) for name, suffix in PLAN["terms"].items()
}
NAMES = {iri: name for name, iri in TERMS.items()}
EDGES = {tuple(pair) for pair in PLAN["edges"]}
HOLDOUT = {tuple(pair) for pair in PLAN["held_out"]}


@dataclass(frozen=True)
class Reference:
    release: str
    iri: URIRef
    role: str

    @property
    def id(self):
        return silver.identity("E-009", self.release, str(self.iri), self.role)


def source(entry, raw):
    if entry not in PINS or entry["imports"]:
        raise ValueError("outside the three review pins")
    sources.check_blob(entry, raw)
    if any(
        entry[field] != value
        for field, value in sources.header(raw, entry["url"]).items()
    ):
        raise ValueError("unreviewed source header")
    return silver.read_graph(entry, raw)


def extract(graph, *, copied=False):
    """Stop at the next named IRI. Retain boundary declarations separately."""
    part = Graph()
    for iri in NAMES:
        part += semantics.neighborhood(graph, iri)
    terms = {node for triple in part for node in triple}
    boundary = {
        node: sorted(v.n3() for v in graph.objects(node, RDF.type))
        for node in terms
        if isinstance(node, URIRef) and node not in NAMES
    }
    counts = dict(
        incident_triples=len(part),
        anonymous_nodes=sum(isinstance(n, BNode) for n in terms),
        external_iris=len(boundary),
        external_classes=sum(OWL.Class.n3() in roles for roles in boundary.values()),
    )
    bounds = PLAN["boundary"]
    if len(NAMES) + counts["external_classes"] > bounds["max_classes"]:
        raise ValueError("class budget exceeded")
    expected = dict(bounds)
    if copied:
        expected["incident_triples"] += 1
    if any(value != expected[field] for field, value in counts.items()):
        raise ValueError("dependency inventory changed")
    return part, boundary, counts


def check_roles(graph):
    kinds = {}
    for iri, name in NAMES.items():
        expected = {OWL.Class}
        if name in PLAN["individuals"]:
            expected.add(OWL.NamedIndividual)
        if set(graph.objects(iri, RDF.type)) != expected or any(
            graph.objects(iri, OWL.deprecated)
        ):
            raise ValueError("declaration or deprecation drift: " + name)
        kinds[iri] = {silver.DECLARATIONS[role] for role in expected}
    direct = {
        (NAMES[x], NAMES[y])
        for x, y in graph.subject_objects(RDFS.subClassOf)
        if x in NAMES and isinstance(y, URIRef) and y in NAMES
    }
    if direct != EDGES | HOLDOUT:
        raise ValueError("unexpected named edges")
    return kinds


def describe(graph, release, kinds):
    """Keep even a held-out or ambiguous record accessible by a release-local ID."""
    ledger = []
    for triple in to_canonical_graph(graph):
        s, p, o = triple
        terms = [n.n3() for n in triple]
        status, role = silver.interpret(graph, triple, kinds)
        reason = "metadata"
        if p == RDFS.subClassOf and s in NAMES and o in NAMES:
            reason = "premise" if (NAMES[s], NAMES[o]) in EDGES else "held-out"
        elif any(isinstance(n, BNode) for n in triple):
            reason = "anonymous context"
        elif s not in NAMES:
            reason = "external reference"
        elif p == RDF.type:
            reason = "declaration"
        elif isinstance(o, URIRef):
            reason = "outside mapping"
        ledger.append(
            dict(
                id=silver.identity("triple", release, terms),
                terms=terms,
                status=status,
                role=role,
                disposition=reason,
            )
        )
    if len(ledger) != len(graph) or len({r["id"] for r in ledger}) != len(graph):
        raise ValueError("incomplete module accounting")
    return sorted(ledger, key=lambda r: r["id"])


class Module:
    def __init__(self, entry, graph, *, fixture=False):
        self.entry = entry
        self.release = entry["sha256"]
        if fixture:
            self.release = silver.identity("synthetic", self.release)
            self.entry = dict(entry, sha256=self.release, scope="synthetic")
        self.kinds = check_roles(graph)
        part, boundary, self.counts = extract(graph, copied=fixture)
        self.ledger = describe(part, self.release, self.kinds)
        self.original = {r["id"]: r for r in self.ledger}
        self.projection = {}
        scoped = {iri: {"class"} for iri in NAMES}
        for iri in NAMES:
            for triple in graph.triples((iri, None, None)):
                s, p, o = triple
                if (p == RDF.type and o == OWL.Class) or (
                    p == RDFS.subClassOf and o in NAMES
                ):
                    status, role = silver.interpret(part, triple, scoped)
                    if status != "supported":
                        raise ValueError("unsupported class projection")
                    self.projection[self.triple(*triple)] = role
        self.excluded = {str(k): v for k, v in boundary.items()}
        self.omitted = len(graph) - len(part)
        self.roles = {}
        self.references = {}
        for iri, kinds in self.kinds.items():
            for role in kinds:
                ref = Reference(self.release, iri, role)
                self.roles[NAMES[iri], role] = ref
                self.references[ref.id] = dict(
                    iri=str(iri),
                    role=role,
                    release=self.release,
                    declaration=self.triple(
                        iri,
                        RDF.type,
                        OWL.Class if role == "class" else OWL.NamedIndividual,
                    ),
                )
        self.edges = {
            pair: self.triple(TERMS[pair[0]], RDFS.subClassOf, TERMS[pair[1]])
            for pair in EDGES | HOLDOUT
        }

    def triple(self, *nodes):
        return silver.identity("triple", self.release, [n.n3() for n in nodes])

    def ref(self, name, role="class"):
        return self.roles[name, role]

    def claim(self, child, parent):
        for ref in (child, parent):
            if (
                ref.role != "class"
                or self.roles.get((NAMES.get(ref.iri), "class")) != ref
            ):
                raise ValueError("out of view or wrong role")
        return bridge.subclass(child.id, parent.id)

    def query(self, child, parent):
        return self.claim(self.ref(child), self.ref(parent))

    def rows(self, *, separated, omit=(), include_control=False):
        """Supply only reviewed class slots and subclass reports to the original finite adapter."""
        scoped = {
            iri: self.ref(name).id if separated else str(iri)
            for iri, name in NAMES.items()
        }
        rows = [dict(kind="release", id=self.release, manifest=self.entry)]
        for iri in sorted(NAMES):
            source = self.triple(iri, RDF.type, OWL.Class)
            if self.projection[source] == "class" and (
                separated or self.original[source]["status"] == "supported"
            ):
                rows.append(
                    dict(
                        kind="triple",
                        release=self.release,
                        subject=scoped[iri],
                        role="class",
                        id=self.triple(iri, RDF.type, OWL.Class),
                        status="supported",
                    )
                )
        for (child, parent), record in sorted(self.edges.items()):
            if (child, parent) in omit or (
                (child, parent) in HOLDOUT and not include_control
            ):
                continue
            if self.projection[record] != "subclass":
                raise ValueError("unexpected role")
            if not separated and self.original[record]["status"] != "supported":
                continue
            x, y = scoped[TERMS[child]], scoped[TERMS[parent]]
            rows.append(
                dict(
                    kind="triple",
                    release=self.release,
                    subject=x,
                    object=y,
                    role="subclass",
                    id=record,
                    assertion=silver.identity(
                        "assertion", self.release, "subclass", x, y
                    ),
                    status="supported",
                )
            )
        return rows

    def view(self, *, separated=True, transitive=True, **options):
        return bridge.admit(
            self.rows(separated=separated, **options),
            {self.release},
            transitive=transitive,
        )

    def inventory(self):
        return dict(
            release=self.entry["release"],
            sha256=self.release,
            header=self.entry["version"],
            roles=self.references,
            counts=self.counts,
            outside=self.omitted,
            disposition=dict(Counter(r["disposition"] for r in self.ledger)),
            exclusions=self.excluded,
            ledger=self.ledger,
        )
