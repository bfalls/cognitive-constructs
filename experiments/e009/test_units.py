"""Offline checks. Fail rather than skip if any historical publisher file is unavailable."""

import os
import unittest
from pathlib import Path

from rdflib import BNode, Graph, URIRef
from rdflib.compare import isomorphic
from rdflib.namespace import OWL, RDF, RDFS

from experiments.e007 import bridge, silver

from .module import EDGES, PINS, PLAN, TERMS, Module, check_roles, extract, source
from .review import DERIVED, LENGTH, boundary_controls, historical_checks, run_view


def objects():
    return Path(os.environ.get("E009_ROOT", ".e007/e008-final")) / "objects"


def scratch(graph):
    copy = Graph()
    copy += graph
    return copy


class Controls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graphs = [
            source(pin, (objects() / pin["sha256"]).read_bytes()) for pin in PINS
        ]

    def test_01_bytes_and_headers(self):
        for entry in PINS:
            raw = (objects() / entry["sha256"]).read_bytes()
            with self.assertRaises(ValueError):
                source(entry, raw + b" ")
            with self.assertRaises(ValueError):
                source(dict(entry, imports=["urn:missing"]), raw)
        with self.assertRaises(ValueError):
            source(PINS[0], (objects() / PINS[1]["sha256"]).read_bytes())

    def test_02_dependency_drift_and_missing_declaration(self):
        for g in self.graphs:
            mutation = scratch(g)
            mutation.remove((TERMS["metre"], RDF.type, OWL.Class))
            with self.assertRaises(ValueError):
                check_roles(mutation)
            mutation = scratch(g)
            mutation.add((URIRef("urn:foreign"), RDFS.subClassOf, TERMS["length"]))
            with self.assertRaises(ValueError):
                extract(mutation)
            mutation = scratch(g)
            mutation.add((TERMS["length"], RDFS.subClassOf, TERMS["base"]))
            with self.assertRaises(ValueError):
                check_roles(mutation)

    def test_03_inputs_disjoint(self):
        modules = [Module(e, g) for e, g in zip(PINS, self.graphs, strict=True)]
        for a, b in zip(modules, modules[1:]):
            self.assertTrue(set(a.references).isdisjoint(b.references))
            self.assertTrue(set(a.original).isdisjoint(b.original))
            with self.assertRaises(ValueError):
                a.claim(a.ref("metre"), b.ref("length"))
            with self.assertRaises(ValueError):
                bridge.admit(
                    a.rows(separated=True) + b.rows(separated=True),
                    {a.release, b.release},
                    transitive=True,
                )
        for m in modules:
            self.assertEqual(len(boundary_controls(m)), 11)
            self.assertEqual(len(m.references), 8)
            self.assertEqual(len(m.ledger) + m.omitted, 7352)
            self.assertEqual(sum(m.inventory()["disposition"].values()), len(m.ledger))

    def test_04_no_license_from_labels_or_anonymous_lists(self):
        for entry, g in zip(PINS, self.graphs, strict=True):
            m = Module(entry, g)
            ids = {
                row["id"]
                for row in m.rows(separated=True)
                if row.get("role") == "subclass"
            }
            self.assertEqual(ids, {m.edges[p] for p in EDGES})
            for name in PLAN["individuals"]:
                iri = TERMS[name]
                self.assertNotEqual(m.ref(name).id, m.ref(name, "individual").id)
                self.assertTrue(
                    any(
                        (b, OWL.oneOf, head) in g and list(g.items(head)) == [iri]
                        for b in g.objects(iri, OWL.equivalentClass)
                        for head in g.objects(b, OWL.oneOf)
                    )
                )
            self.assertEqual(
                {m.original[r]["status"] for r in ids}, {"supported", "quarantined"}
            )
            self.assertEqual(
                sum(m.original[r]["status"] == "quarantined" for r in ids), 3
            )
            self.assertFalse(
                any(r["id"] in ids and r["disposition"] != "premise" for r in m.ledger)
            )

    def test_05_history_stays_outside_the_projection(self):
        jan, july, october = map(historical_checks, self.graphs)
        changed = [
            {
                k
                for k in old["definitions"]
                if old["definitions"][k] != new["definitions"][k]
            }
            for old, new in [(jan, july), (july, october)]
        ]
        self.assertEqual(changed, [{"0000297", "0000298", "0010009"}, {"0000326"}])
        for record in (jan, july, october):
            self.assertTrue(record["deprecated"])
        self.assertEqual(
            [jan["replacement"], july["replacement"], october["replacement"]],
            [[], [silver.OBO + "UO_0000039"], [silver.OBO + "UO_0000039"]],
        )
        for field in ("named", "old_parent", "enumerated", "collision"):
            self.assertEqual(
                [jan[field], july[field], october[field]], [True, False, False], field
            )

    def test_06_anonymous_backlinks(self):
        # Include incoming structures, then stop at a second named owner.
        for graph in self.graphs:
            part, external, _ = extract(graph)
            self.assertIn(URIRef(silver.OBO + "UO_0000298"), external)
            for triple in part:
                for node in triple:
                    if isinstance(node, BNode):
                        self.assertTrue(
                            set(graph.triples((node, None, None))) <= set(part)
                        )
                        self.assertTrue(
                            set(graph.triples((None, None, node))) <= set(part)
                        )

    def test_07_role_gate_on_plain_individual(self):
        for e, g in zip(PINS, self.graphs, strict=True):
            m = Module(e, g)
            copied = scratch(g)
            copied.remove((TERMS["metre"], RDF.type, OWL.NamedIndividual))
            with self.assertRaises(ValueError):
                check_roles(copied)
            self.assertEqual(set(m.edges.values()) <= m.original.keys(), True)
            for ref in m.references.values():
                self.assertIn(ref["declaration"], m.original)

    def test_08_post_run_dependency_blind_spot(self):
        # Follow-up to the first structural review, not a pre-run oracle.
        centi = URIRef(silver.OBO + "UO_0000298")
        definition = URIRef(silver.OBO + "IAO_0000115")
        slices = []
        definitions = []
        for g in self.graphs:
            part, boundary, _ = extract(g)
            self.assertIn(centi, boundary)
            self.assertEqual(len(set(part.subjects(OWL.someValuesFrom, centi))), 2)
            self.assertFalse(list(part.objects(centi, definition)))
            (text,) = g.objects(centi, definition)
            definitions.append(text)
            slices.append(part)
        self.assertNotEqual(definitions[0], definitions[1])
        self.assertEqual(definitions[1], definitions[2])
        self.assertTrue(all(isomorphic(slices[0], part) for part in slices[1:]))


class Grounded(unittest.TestCase):
    def test_views(self):
        results = []
        for entry in PINS:
            graph = source(entry, (objects() / entry["sha256"]).read_bytes())
            m = Module(entry, graph)
            report = run_view(m, graph)
            results.append(report["transitive"])
            for proof in report["witnesses"]:
                if tuple(proof["edge"]) in DERIVED:
                    self.assertIn(m.edges[LENGTH], silver.encode(proof))
        self.assertEqual(results, [dict(accepted=10, unknown=26)] * 3)
