"""Release-local graph review. No generated mappings or negative evidence."""

from collections import Counter
from rdflib import BNode, URIRef
from rdflib.compare import to_canonical_graph
from rdflib.namespace import RDF, RDFS, OWL, SKOS

from experiments.e007 import semantics, silver
from .sources import pinned, verify_release

DEFINITION = URIRef(silver.OBO + "IAO_0000115")
REPLACED = URIRef(silver.OBO + "IAO_0100001")
FIELDS = {
    "label": (RDFS.label, SKOS.prefLabel, SKOS.altLabel),
    "definition": (DEFINITION, SKOS.definition),
    "roles": (RDF.type,),
    "deprecated": (OWL.deprecated,),
    "replacement": (REPLACED,),
    "alignment": (SKOS.exactMatch,),
    "imports": (OWL.imports,),
}


def values(graph, iri, predicates):
    return sorted(
        [p.n3(), v.n3()]
        for p in predicates
        for v in graph.objects(iri, p)
        if not isinstance(v, BNode)
    )


def entities(graph):
    return {
        s
        for s in graph.subjects()
        if isinstance(s, URIRef) and (s, RDF.type, OWL.Ontology) not in graph
    }


def components(graph):
    """Canonicalize independent anonymous components, preserving shared nodes and multiplicity."""
    seen = set()
    parts = Counter()
    for triple in graph:
        anonymous = [term for term in triple if isinstance(term, BNode)]
        if not anonymous:
            parts[(triple,)] += 1
        elif anonymous[0] not in seen:
            group = semantics.neighborhood(graph, anonymous[0])
            seen.update(t for row in group for t in row if isinstance(t, BNode))
            parts[tuple(sorted(to_canonical_graph(group)))] += 1
    return parts


def compare_graphs(left, right):
    before, after = entities(left), entities(right)
    first, second = components(left), components(right)
    result = dict(
        added=sorted(map(str, after - before)),
        removed=sorted(map(str, before - after)),
        graph_equal=first == second,
        changes={},
        admission=False,
    )
    changed = (first - second) + (second - first)
    affected = {
        term
        for part in changed
        for row in part
        for term in row
        if isinstance(term, URIRef)
        and (
            term in before
            or term in after
            or (term, RDF.type, OWL.Ontology) in left
            or (term, RDF.type, OWL.Ontology) in right
        )
    }
    result["changed_components"] = sum(changed.values())
    result["anonymous_or_global"] = []
    by_term = {}
    constraints = set()
    for direction, delta in [("old", first - second), ("new", second - first)]:
        for part, copies in delta.items():
            record = dict(
                triples=sorted([t.n3() for t in row] for row in part), copies=copies
            )
            owners = set(t for row in part for t in row if t in affected)
            if any(
                p
                in (
                    RDFS.subClassOf,
                    RDFS.subPropertyOf,
                    RDFS.domain,
                    RDFS.range,
                    RDF.type,
                )
                or str(p).startswith(str(OWL))
                and p
                not in (
                    OWL.versionIRI,
                    OWL.deprecated,
                    OWL.versionInfo,
                    OWL.annotatedTarget,
                    OWL.annotatedSource,
                    OWL.annotatedProperty,
                )
                for _, p, o in part
                if not (p == RDF.type and o == OWL.Axiom)
            ):
                constraints.update(owners)
            if not owners:
                result["anonymous_or_global"].append([direction, record])
            for owner in owners:
                by_term.setdefault(owner, dict(old=[], new=[]))[direction].append(
                    record
                )
    for node in sorted(affected):
        change = {}
        for field, predicates in FIELDS.items():
            a, b = (values(g, node, predicates) for g in (left, right))
            if a != b:
                change[field] = dict(old=a, new=b)
        change["relationships"] = {
            k: sorted(v, key=silver.encode) for k, v in by_term[node].items()
        }
        # Only ask the E-007 proof checker about local object-property fragments.
        # Other roles can occur thousands of times in unrelated annotations.
        if any((node, RDF.type, OWL.ObjectProperty) in g for g in (left, right)):
            change["review"] = semantics.compare(left, right, node)
        else:
            change["review"] = dict(status="unresolved", authorized=False)
        change["constraint_change"] = node in constraints
        result["changes"][str(node)] = change
    result["anonymous_or_global"].sort(key=silver.encode)
    return result


def diff(store, source, old, new, variant):
    entries = [pinned(store, source, t, variant) for t in (old, new)]
    graphs = []
    for e in entries:
        verify_release(store, e)
        if e["format"] != "xml":
            raise ValueError("comparison requires RDF/XML")
        graphs.append(silver.read_graph(e, store.read(e["sha256"])))
    report = compare_graphs(*graphs)
    report["serialization_only"] = (
        report["graph_equal"] and entries[0]["sha256"] != entries[1]["sha256"]
    )
    report["artifacts"] = [e["sha256"] for e in entries]
    key = store.save(report)
    return dict(
        report=key,
        changed=len(report["changes"]),
        added=len(report["added"]),
        removed=len(report["removed"]),
        serialization_only=report["serialization_only"],
        scope="publisher graphs only, semantic transfer unresolved",
    )
