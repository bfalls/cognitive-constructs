"""Trace two finite class restrictions to a separately named definition."""

from rdflib.namespace import OWL, RDFS


def boundary_definition(part, graph, unit, prefix, prop, definition):
    paths = []
    for node in part.subjects(OWL.someValuesFrom, prefix):
        if (node, OWL.onProperty, prop) not in part:
            continue
        if (unit, RDFS.subClassOf, node) in part:
            paths.append("subClassOf")
        for eq in part.objects(unit, OWL.equivalentClass):
            for head in part.objects(eq, OWL.intersectionOf):
                if node in part.items(head):
                    paths.append("equivalentClass/intersectionOf")
    literal = graph.value(prefix, definition, any=False)
    return paths, literal
