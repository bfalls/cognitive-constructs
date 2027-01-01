"""Compile an explicitly limited RDF graph projection, without entailment."""
from collections import Counter
import json
from itertools import combinations

from rdflib import BNode, Graph, Literal, URIRef
from rdflib.compare import isomorphic, to_canonical_graph
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, SKOS

from .bronze import digest, verify

OBO = "http://purl.obolibrary.org/obo/"
TEXT = {RDFS.label, RDFS.comment, SKOS.altLabel, SKOS.prefLabel, SKOS.definition,
        SKOS.example, SKOS.scopeNote, URIRef(OBO + "IAO_0000115"), URIRef(OBO + "IAO_0000118")}
DECLARATIONS = {OWL.Class: "class", OWL.ObjectProperty: "relation",
                OWL.NamedIndividual: "individual", OWL.AnnotationProperty: "annotation"}
HEADERS = {OWL.versionIRI, OWL.imports, OWL.versionInfo, DCTERMS.license, RDF.type}


def encode(record):
    return json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def identity(*parts):
    return "sha256:" + digest(encode(parts).encode("utf-8"))


def read_graph(entry, data):
    if b"<!DOCTYPE" in data.upper() or b"\0" in data:
        raise ValueError("only DTD-free UTF-8 RDF/XML allowed")
    data.decode("utf-8")
    graph = Graph().parse(data=data, format="xml", publicID=entry["url"])
    if len(graph) > 10000:
        raise ValueError("graph too large")
    return graph


def parse(entry, data):
    graph = read_graph(entry, data)
    iri = URIRef(entry["ontology"])
    licenses = {URIRef("http://purl.org/dc/elements/1.1/license"), DCTERMS.license}
    if (set(graph.subjects(RDF.type, OWL.Ontology)) != {iri}
            or set(graph.objects(iri, OWL.versionIRI)) != {URIRef(entry["version"])}
            or {v for p in licenses for v in graph.objects(iri, p)} != {URIRef(entry["license"])}):
        raise ValueError("ontology, version or license mismatch")
    imports = set(graph.subject_objects(OWL.imports))
    if imports != {(iri, URIRef(i)) for i in entry["imports"]}:
        raise ValueError("undeclared or missing imports")
    return graph


def closure(inputs):
    """Resolve only pinned logical or version IRIs. Each artifact is visited once."""
    targets = {}
    parsed = {}
    for entry, data in inputs:
        verify(entry, data)
        key = entry["sha256"]
        if key in parsed and entry != parsed[key][0]:
            raise ValueError("conflicting artifact description")
        for iri in (entry["ontology"], entry["version"]):
            if targets.setdefault(iri, key) != key:
                raise ValueError("ambiguous import")
        if key not in parsed:
            parsed[key] = entry, parse(entry, data)
    for key, (entry, graph) in sorted(parsed.items()):
        if not set(entry["imports"]) <= targets.keys():
            raise ValueError("unresolved import")
        yield entry, graph, {i: targets[i] for i in entry["imports"]}


def interpret(graph, triple, kinds):
    s, p, o = triple
    if (s, RDF.type, OWL.Ontology) in graph and (p in HEADERS - {RDF.type} or
                                                (p == RDF.type and o == OWL.Ontology)):
        return "metadata", "header"
    if not isinstance(s, URIRef):
        return "deferred", "anonymous structure"
    if p in TEXT and isinstance(o, Literal):
        return "metadata", "annotation"
    if p == RDF.type and o in DECLARATIONS:
        if len(kinds[s]) > 1 or (s, RDF.type, OWL.Ontology) in graph:
            return "quarantined", "multiple identity roles"
        return "supported", DECLARATIONS[o]
    if p == RDFS.subClassOf and isinstance(o, URIRef):
        if all(kinds.get(x) == {"class"} for x in (s, o)):
            return "supported", "subclass"
        return "quarantined", "ambiguous or undeclared class"
    if p == RDF.type and kinds.get(o) == {"class"}:
        if kinds.get(s) == {"individual"}:
            return "supported", "instance"
        return "quarantined", "ambiguous or undeclared individual"
    return "deferred", "outside fragment"


def signature(graph, iri):
    """Compare outgoing structural axioms with anonymous arguments, ignoring labels."""
    result = Graph()
    pending = [iri]
    seen = set()
    while pending:
        node = pending.pop()
        if node in seen:
            continue
        seen.add(node)
        for predicate, value in graph.predicate_objects(node):
            if (isinstance(node, BNode) or predicate in (RDF.type, RDFS.subClassOf,
                    RDFS.subPropertyOf, RDFS.domain, RDFS.range) or str(predicate).startswith(str(OWL))):
                result.add((node, predicate, value))
                if isinstance(value, BNode):
                    pending.append(value)
    return result


def compare_modules(modules):
    for (a, g, _), (b, h, _) in combinations(modules, 2):
        for kind in (OWL.Class, OWL.ObjectProperty):
            common = set(g.subjects(RDF.type, kind)) & set(h.subjects(RDF.type, kind))
            for iri in sorted(x for x in common if isinstance(x, URIRef)):
                yield dict(kind="comparison", id=identity("comparison", a["sha256"], b["sha256"],
                                                           str(kind), str(iri)),
                           releases=[a["sha256"], b["sha256"]], entity=str(iri), declaration=str(kind),
                           same_signature=isomorphic(signature(g, iri), signature(h, iri)),
                           same_labels=set(g.objects(iri, RDFS.label)) == set(h.objects(iri, RDFS.label)))


def compile_module(inputs):
    records = []
    statements = {}
    modules = list(closure(inputs))
    records.extend(compare_modules(modules))
    for entry, graph, imports in modules:
        release = entry["sha256"]
        records.append(dict(kind="release", id=release, manifest=entry,
                            dependencies=imports, triples=len(graph)))
        kinds = {}
        for iri, cls in graph.subject_objects(RDF.type):
            if isinstance(iri, URIRef) and cls in DECLARATIONS:
                kinds.setdefault(iri, set()).add(DECLARATIONS[cls])
        # Graph-scoped canonical blank nodes preserve restrictions and list links.
        for iri in list(kinds):
            if (iri, RDF.type, OWL.Ontology) in graph:
                kinds[iri].add("ontology")
        for triple in to_canonical_graph(graph):
            s, p, o = triple
            status, role = interpret(graph, triple, kinds)
            terms = [node.n3() for node in triple]
            rid = identity("triple", release, terms)
            row = dict(kind="triple", id=rid, release=release, terms=terms,
                       status=status, role=role)
            if status == "supported":
                row.update(subject=str(s), object=str(o))
            if role in ("subclass", "instance"):
                key = identity("claim", role, str(s), str(o))
                row["assertion"] = key
                statements[key] = dict(kind="assertion", id=key, relation=role,
                                       subject=str(s), object=str(o))
            records.append(row)
    records.extend(statements.values())
    if len(records) != len({r["id"] for r in records}):
        raise ValueError("duplicate canonical identity")
    return sorted(records, key=lambda r: (r["kind"], r["id"]))


def publish(rows, path):
    # Each row is independent of its storage position.
    with path.open("x", encoding="utf-8", newline="\n") as output:
        for row in rows:
            output.write(encode(row) + "\n")


def summarize(rows):
    for release in (r for r in rows if r["kind"] == "release"):
        triples = [r for r in rows if r.get("release") == release["id"]]
        if len(triples) != release["triples"] or len({t["id"] for t in triples}) != len(triples):
            raise ValueError("incomplete accounting")
        print(release["manifest"]["name"], len(triples), dict(Counter(t["status"] for t in triples)),
              dict(Counter(t["role"] for t in triples)))
