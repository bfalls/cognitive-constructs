"""Read-only, release-local comparison. No output is a kernel rule."""
from itertools import combinations

from rdflib import BNode, Graph, Literal, URIRef
from rdflib.compare import isomorphic
from rdflib.namespace import OWL, RDF, RDFS


def neighborhood(graph, focus):
    """Find owning axioms in either direction, following anonymous lists and restrictions."""
    todo = [focus]
    seen = set()
    result = Graph()
    while todo:
        term = todo.pop()
        if term in seen:
            continue
        seen.add(term)
        for pattern in ((term, None, None), (None, None, term), (None, term, None)):
            for triple in graph.triples(pattern):
                result.add(triple)
                todo.extend(x for x in triple if isinstance(x, BNode) and x not in seen)
    return result


def partition(graph, focus):
    axioms, notes = Graph(), Graph()
    for s, p, o in neighborhood(graph, focus):
        # Restrict comparison to the local OWL/RDFS vocabulary.
        formal = (p in (RDF.type, RDF.first, RDF.rest, RDFS.domain, RDFS.range,
                        RDFS.subClassOf, RDFS.subPropertyOf)
                  or str(p).startswith(str(OWL)) and p not in
                  (OWL.versionInfo, OWL.versionIRI, OWL.deprecated, OWL.annotatedProperty,
                   OWL.annotatedTarget, OWL.annotatedSource))
        (axioms if formal else notes).add((s, p, o))
    return axioms, notes


def compare(left, right, focus):
    """Compare one IRI in two modules. Proof scope is deliberately small."""
    a, an = partition(left, focus)
    b, bn = partition(right, focus)
    common = dict(iri=str(focus), annotations_match=isomorphic(an, bn),
                  structural_match=isomorphic(a, b), logical_counts=[len(a), len(b)],
                  authorized=False)

    def verdict(status, reason):
        return dict(common, status=status, reason=reason)

    declaration = (focus, RDF.type, OWL.ObjectProperty)
    if declaration not in a or declaration not in b:
        return verdict("unresolved", "One or both modules lack the object property declaration.")
    if len(a) == 1 or len(b) == 1:
        return verdict("unresolved", "Declaration without a local logical constraint.")
    if common["structural_match"]:
        return verdict("matching structure", "Incident axiom graphs including anonymous links are isomorphic. Named dependencies require separate review.")

    # Limit proof-producing cases to simple user-named roles. In particular,
    # owl:bottomObjectProperty and owl:Nothing cannot supply ordinary witnesses.
    def ordinary(term):
        return isinstance(term, URIRef) and not str(term).startswith(
            (str(OWL), str(RDF), str(RDFS)))

    if not ordinary(focus):
        return verdict("unresolved", "Built-in role semantics outside comparison fragment.")

    def inverse_only(g):
        pairs = set()
        for s, p, o in g:
            if (s, p, o) == declaration:
                continue
            if p != OWL.inverseOf or not ordinary(s) or not ordinary(o):
                return None
            pairs.add(frozenset((s, o)))
        return pairs

    inverses = inverse_only(a)
    if inverses and inverses == inverse_only(b):
        return verdict("demonstrated equivalence", "Isolated named inverse axioms coincide after reversing inverseOf, which is symmetric under OWL object-property semantics.")
    # Scoped test: can a required positive observation have the same subject?
    def domain_only(g):
        domains = set(g.objects(focus, RDFS.domain))
        if len(g) == 2 and len(domains) == 1:
            domain, = domains
            if ordinary(domain):
                return domain
    x, y = domain_only(a), domain_only(b)
    if x and y:
        scope = f"For one required positive pair its subject must belong to both {x} and {y}."
        if any((u, OWL.disjointWith, v) in g for g in (left, right) for u, v in ((x, y), (y, x))):
            return verdict("demonstrated incompatibility", scope + " Declared disjointness in the combined context forbids that witness. Empty extensions remain possible.")
        return verdict("conditional compatibility", scope + " In the isolated domain-only fragment a common subject and a single pair satisfy both. Check that guard and any external constraints before reuse.")
    return verdict("unresolved", "Incident axioms differ outside the proved fragments. Compare inverse roles, domains, ranges and ordered chains in each context.")


def compare_views(graphs):
    for a, b in combinations(sorted(graphs), 2):
        left, right = graphs[a], graphs[b]
        shared = set(left.subjects(RDF.type, OWL.ObjectProperty)) & set(right.subjects(RDF.type, OWL.ObjectProperty))
        for prop in sorted(x for x in shared if isinstance(x, URIRef)):
            yield a, b, compare(left, right, prop)



def main():
    """Report local differences and anonymous dependencies from verified Bronze files."""
    import argparse
    import json
    from pathlib import Path
    from rdflib.compare import to_canonical_graph
    from .bronze import acquire, manifest
    from .silver import OBO, parse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entity", help="OBO local ID or absolute IRI")
    parser.add_argument("--cache", type=Path, default=Path(".e007/bronze"))
    args = parser.parse_args()
    focus = URIRef(args.entity if ":" in args.entity else OBO + args.entity)
    views = {e["name"]:parse(e, b) for e, b in acquire(args.cache, manifest())}
    for left, right in combinations(sorted(views), 2):
        print(json.dumps(compare(views[left], views[right], focus), sort_keys=True))
        for name in (left, right):
            graph = views[name]
            for section, part in zip(("structure", "notes"), partition(graph, focus)):
                print(name, section)
                for triple in sorted(tuple(t.n3() for t in row) for row in to_canonical_graph(part)):
                    print(*triple)


if __name__ == "__main__":
    main()
