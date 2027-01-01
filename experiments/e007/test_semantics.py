"""Comparison controls. Local formal checks never authorize a mapping."""
from pathlib import Path
import unittest

from rdflib import Graph, Literal, URIRef, BNode
from rdflib.collection import Collection
from rdflib.namespace import OWL, RDF, RDFS

from .bronze import acquire, manifest
from .semantics import compare, neighborhood
from .silver import OBO, parse

P = URIRef(OBO + "BFO_0000066")
A, B = URIRef("urn:A"), URIRef("urn:B")


def property_graph():
    return Graph().add((P, RDF.type, OWL.ObjectProperty))


class Review(unittest.TestCase):
    def check(self, a, b, status):
        r = compare(a, b, P)
        self.assertEqual(r["status"], status)
        self.assertTrue(r["reason"])
        self.assertFalse(r["authorized"])
        return r

    def test_labels_are_annotations(self):
        a = property_graph().add((P, RDFS.domain, A)).add((P, RDFS.label, Literal("this")))
        b = property_graph().add((P, RDFS.domain, A)).add((P, RDFS.label, Literal("that")))
        self.assertFalse(self.check(a, b, "matching structure")["annotations_match"])
        self.check(Graph(), Graph(), "unresolved")
        self.check(property_graph(), property_graph(), "unresolved")

    def test_inverse_direction_and_alias(self):
        a = property_graph().add((P, OWL.inverseOf, A))
        b = property_graph().add((A, OWL.inverseOf, P))
        self.check(a, b, "demonstrated equivalence")
        self.check(a, property_graph().add((P, OWL.inverseOf, B)), "unresolved")

    def test_scoped_guard(self):
        a = property_graph().add((P, RDFS.domain, A))
        b = property_graph().add((P, RDFS.domain, B))
        self.check(a, b, "conditional compatibility")
        self.check(a, property_graph().add((P, RDFS.domain, OWL.Nothing)), "unresolved")
        a.add((B, OWL.disjointWith, A))
        self.check(a, b, "demonstrated incompatibility")
        b.add((P, RDFS.range, A))
        self.check(a, b, "unresolved")

    def test_incoming_and_order(self):
        def chain(roles):
            g = property_graph()
            root = BNode()
            Collection(g, root, roles)
            return g.add((A, OWL.propertyChainAxiom, root))
        self.check(chain([P, B]), chain([P, B]), "matching structure")
        self.check(chain([P, B]), chain([B, P]), "unresolved")

    def test_releases(self):
        views = {e["name"]: parse(e, b) for e,b in acquire(Path(".e007/bronze"), manifest())}
        a, b = views["bfo"], views["ro"]
        self.check(a, b, "unresolved")
        part = URIRef(OBO + "BFO_0000050")
        self.assertEqual({tuple(b.items(x)) for x in b.objects(P, OWL.propertyChainAxiom)},
                         {(part, P), (P, part)})
        self.assertFalse(list(a.objects(P, OWL.propertyChainAxiom)))
        for g, suffix in ((a, "0000183"), (b, "0000067")):
            inverse = URIRef(OBO + "BFO_" + suffix)
            self.assertIn((P, OWL.inverseOf, inverse), neighborhood(g, inverse))
        for prop, ids in ((RDFS.domain, ("0000015", "0000035")),
                          (RDFS.range, ("0000029", "0000040"))):
            expression = a.value(P, prop)
            self.assertEqual(set(a.items(a.value(expression, OWL.unionOf))),
                             {URIRef(OBO + "BFO_" + i) for i in ids})
        for prop, suffix in ((RDFS.domain, "0000003"), (RDFS.range, "0000004")):
            self.assertEqual(set(b.objects(P, prop)), {URIRef(OBO + "BFO_" + suffix)})
            self.assertFalse(list(b.objects(URIRef(OBO + "BFO_0000067"), prop)))
        root = URIRef(OBO + "BFO_0000183")
        for forward, reverse in ((RDFS.domain, RDFS.range), (RDFS.range, RDFS.domain)):
            def members(role, predicate):
                expression = a.value(role, predicate)
                return set(a.items(a.value(expression, OWL.unionOf)))
            self.assertEqual(members(P, forward), members(root, reverse))
        self.assertEqual(len(list(b.subjects(RDF.first, P))), 2)
        for g in (a, b):
            self.assertFalse(any(g.subjects(OWL.equivalentProperty, P)))
            self.assertFalse(any(g.objects(P, OWL.equivalentProperty)))
