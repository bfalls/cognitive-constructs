"""Synthetic controls plus a separate offline evaluation of the frozen releases."""
from dataclasses import replace
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from rdflib import BNode, Graph, Literal, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SKOS, DCTERMS

from src.kernel import Audit, Evidence
from .bridge import admit, explanation, subclass
from .bronze import acquire, digest, manifest
from .silver import OBO, compile_module, publish


def example(name, imports=()):
    """Original synthetic RDF/XML, generated in memory."""
    prefix = "https://example.org/"
    iri = URIRef(prefix + "module/" + name)
    g = Graph()
    g.add((iri, RDF.type, OWL.Ontology))
    g.add((iri, OWL.versionIRI, URIRef(iri + "/1")))
    g.add((iri, DCTERMS.license, URIRef(prefix + "license")))
    for dep in imports:
        g.add((iri, OWL.imports, URIRef(dep)))
    x, y, z, alt, i, p = (URIRef(prefix + value) for value in "xyzair")
    for node in (x, y, z, alt):
        g.add((node, RDF.type, OWL.Class))
        g.add((node, RDFS.label, Literal("same", lang="en")))
    g.add((x, SKOS.altLabel, Literal("alias")))
    g.add((i, RDF.type, OWL.NamedIndividual))
    g.add((i, RDF.type, x))
    g.add((p, RDF.type, OWL.ObjectProperty))
    g.add((p, RDF.type, OWL.TransitiveProperty))
    restriction = BNode()
    g.add((x, RDFS.subClassOf, restriction))
    g.add((restriction, RDF.type, OWL.Restriction))
    g.add((restriction, OWL.onProperty, p))
    g.add((restriction, OWL.someValuesFrom, alt))
    g.add((x, RDFS.subClassOf, URIRef(prefix + "undeclared")))
    for child, parent in ((x, y), (y, z), (x, alt), (alt, z)):
        g.add((child, RDFS.subClassOf, parent))
    data = g.serialize(format="xml", encoding="utf-8")
    entry = dict(name=name, ontology=str(iri), version=str(iri) + "/1", sha256=digest(data),
                 url=str(iri), license=prefix + "license", imports=list(imports), format="xml")
    return entry, data


class Controls(unittest.TestCase):
    def test_cache(self):
        entry, data = example("a")
        with TemporaryDirectory() as folder:
            cache = Path(folder)
            path = cache / entry["sha256"]
            with self.assertRaises(FileNotFoundError):
                acquire(cache, [entry])
            path.write_bytes(data)
            with patch("experiments.e007.bronze.urlopen", side_effect=AssertionError):
                self.assertEqual(acquire(cache, [entry], True), [(entry, data)])
                path.write_bytes(data + b"x")
                with self.assertRaises(ValueError):
                    acquire(cache, [entry], True)
                self.assertEqual(path.read_bytes(), data + b"x")

    def test_bad_fetch(self):
        entry, data = example("wrong")
        with TemporaryDirectory() as temp, patch("experiments.e007.bronze.urlopen") as client:
            client.return_value.__enter__.return_value.read.return_value = data + b"!"
            with self.assertRaises(ValueError):
                acquire(Path(temp), [entry], True)
            self.assertEqual(list(Path(temp).iterdir()), [])

    def test_imports(self):
        a = example("a")
        b = example("b", [a[0]["version"]])
        with self.assertRaisesRegex(ValueError, "unresolved"):
            compile_module([b])
        for key in ("license", "version", "ontology", "imports"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                compile_module([(dict(b[0], **{key: [] if key == "imports" else "urn:wrong"}), b[1])])
        rows = compile_module([b, a, a])
        self.assertEqual(rows, compile_module([a, b]))
        self.assertEqual(sum(r["kind"] == "assertion" for r in rows), 5)
        self.assertEqual(sum(r.get("role") == "subclass" for r in rows), 8)
        self.assertEqual(sum(r.get("role") == "instance" for r in rows), 2)
        self.assertEqual(sum(r.get("status") == "quarantined" for r in rows), 2)
        self.assertEqual(sum(r.get("role") == "class" for r in rows), 8)
        self.assertTrue(any("someValuesFrom" in r["terms"][1] and r["status"] == "deferred"
                            for r in rows if r["kind"] == "triple"))
        self.assertTrue(any("altLabel" in r["terms"][1] and r["status"] == "metadata"
                            for r in rows if r["kind"] == "triple"))
        self.assertTrue(any(r.get("dependencies") == {a[0]["version"]: a[0]["sha256"]} for r in rows))

    def test_shadow_and_external_entities(self):
        entry, data = example("external")
        with self.assertRaises(ValueError):
            compile_module([(entry, data + b" "),(entry, data)])
        dtd = b'<!DOCTYPE root SYSTEM "https://example.org/hidden.dtd">' + data
        with self.assertRaises(ValueError):
            compile_module([(dict(entry, sha256=digest(dtd)), dtd)])
        rows = compile_module([(entry, data)])
        self.assertEqual(len({row["id"] for row in rows}), len(rows))
        self.assertFalse(any(row.get("relation") == "subclass" and
                             row["object"].endswith("undeclared") for row in rows))

    def test_ambiguous_roles(self):
        entry, data = example("roles")
        g = Graph().parse(data=data, format="xml")
        g.add((URIRef("https://example.org/x"), RDF.type, OWL.ObjectProperty))
        data = g.serialize(format="xml", encoding="utf-8")
        rows = compile_module([(dict(entry, sha256=digest(data)), data)])
        self.assertFalse(any(r.get("subject") == "https://example.org/x" and
                             r.get("role") == "subclass" for r in rows))
        self.assertTrue(any(r.get("role") == "multiple identity roles" for r in rows))

    def test_routes_and_revision(self):
        source = example("a")
        rows = compile_module([source])
        view = admit(rows, {source[0]["sha256"]}, transitive=True)
        x, y, z, alt = ("https://example.org/" + c for c in "xyza")
        goal = subclass(x, z)
        edge = subclass(x, y)
        trace = view.evaluate(goal).snapshot.trace
        self.assertEqual(len(trace.warrants[goal]), 2)
        self.assertEqual(view.evaluate(subclass(z, x)).judgment, "U")
        target = trace.warrants[edge][0].evidence[0]
        view.revise("checker", 1, "remove one path", (Audit("a", target, "disqualified"),))
        answer = view.evaluate(goal)
        self.assertEqual(answer.judgment, "A")
        self.assertIn(subclass(x, alt), explanation(answer.snapshot.trace, goal))
        self.assertNotIn(edge, answer.snapshot.trace.warrants)
        source_id = source[0]["sha256"]
        view.revise("steward", 2, "synthetic challenge",
                    (Evidence("counter", source_id, goal.opposite(), "fixture only"),))
        self.assertEqual(view.evaluate(goal).judgment, "C")
        view.revise("checker", 3, "correct", (Audit("retract", "counter", "wrong scope"),))
        self.assertEqual(view.evaluate(goal).judgment, "A")
        self.assertEqual(view.evaluate(goal, 3).judgment, "C")


class Release(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pins = manifest()
        cls.inputs = acquire(Path(".e007/bronze"), cls.pins)
        cls.rows = compile_module(cls.inputs)
        cls.bfo = cls.pins[0]["sha256"]

    def test_accounting(self):
        for entry, data in self.inputs:
            triples = [r for r in self.rows if r.get("release") == entry["sha256"]]
            raw = Graph().parse(data=data, format="xml", publicID=entry["url"])
            self.assertEqual(len(raw), len(triples))
            self.assertEqual(len(set(r["id"] for r in triples)), len(raw))
            self.assertTrue(all(r["status"] in {"supported", "metadata", "deferred", "quarantined"}
                                for r in triples))
            self.assertTrue(any("onProperty" in r["terms"][1] and r["status"] == "deferred"
                                for r in triples))
        self.assertEqual(len({r["id"] for r in self.rows}), len(self.rows))
        self.assertTrue(any(r.get("entity") == OBO + "BFO_0000066" and not r["same_signature"]
                            for r in self.rows))

    def test_complete_graph_replay(self):
        from rdflib.compare import isomorphic
        from rdflib.util import from_n3

        for entry, data in self.inputs:
            original = Graph().parse(data=data, format="xml", publicID=entry["url"])
            restored = Graph()
            for row in self.rows:
                if row.get("release") == entry["sha256"]:
                    restored.add(tuple(from_n3(t) for t in row["terms"]))
            self.assertTrue(isomorphic(original, restored))

    def test_frozen_boundaries(self):
        # Inspect signed semantics independently of the adapter and of label matching.
        common = URIRef(OBO + "BFO_0000066")
        local = URIRef(OBO + "BFO_0000040")
        expected = {"bfo": "BFO_0000183", "ro": "BFO_0000067"}
        for entry, data in self.inputs:
            g = Graph().parse(data=data, format="xml")
            self.assertIn((common, OWL.inverseOf, URIRef(OBO + expected[entry["name"]])), g)
            self.assertFalse(list(g.objects(None, OWL.imports)))
            if entry["name"] == "bfo":
                self.assertTrue(any((node, RDF.type, OWL.Restriction) in g
                                    for node in g.objects(local, RDFS.subClassOf)))
        self.assertFalse(any(r["kind"] == "assertion" and r["relation"] != "subclass"
                             for r in self.rows))
        self.assertEqual(len([r for r in self.rows if r["kind"] == "comparison"]), 17)

    def test_scope(self):
        ro = next(e["sha256"] for e in self.pins if e["name"] == "ro")
        with self.assertRaises(ValueError):
            admit(self.rows, {ro, self.bfo}, transitive=True)
        view = admit(self.rows, {ro}, transitive=False)
        self.assertEqual(len(view.history()[1].records), 12)
        self.assertEqual({atom.predicate.split(":")[0] for atom in view.history()[1].trace.support},
                         {"subclass"})
        self.assertEqual(sum(r["kind"] == "assertion" for r in self.rows), 35)
        self.assertEqual(sum(r.get("role") == "subclass" for r in self.rows), 47)

    def test_equivalence(self):
        with TemporaryDirectory() as folder:
            file = Path(folder) / "snapshot.jsonl"
            publish(self.rows, file)
            restored = [json.loads(line) for line in file.read_text(encoding="utf8").split("\n") if line]
        self.assertEqual(restored, compile_module(reversed(self.inputs)))
        direct = admit(restored, {self.bfo}, transitive=False)
        view = admit(self.rows, {self.bfo}, transitive=True)
        trace = view.history()[-1].trace
        # Independent oracle walks the publisher graph, with no compiler or kernel rules.
        g = Graph().parse(data=self.inputs[0][1], format="xml")
        classes = {c for c in g.subjects(RDF.type, OWL.Class) if isinstance(c, URIRef)}
        expected = {subclass(str(a), str(b)) for a in classes
                    for b in g.transitive_objects(a, RDFS.subClassOf) if b in classes and a != b}
        self.assertEqual(len(classes), 36)
        self.assertEqual(len(direct.history()[1].trace.warrants), 35)
        self.assertEqual(expected, set(trace.warrants))
        self.assertEqual(set(trace.support), expected)
        for atom in expected:
            for goal, route in explanation(trace, atom).items():
                if isinstance(route, tuple):
                    for rid in route:
                        record = next(r for r in self.rows if r["id"] == rid)
                        self.assertEqual(record["release"], self.bfo)
                        self.assertEqual(goal, subclass(record["subject"], record["object"]))
                else:
                    self.assertEqual(route.head, goal)
                    self.assertEqual(len(route.premises), 2)
                    left, right = route.premises
                    self.assertEqual(left.predicate, "subclass:" + right.subject)
                    self.assertEqual(goal, replace(right, subject=left.subject))
        material, independent, continuant, entity, process, occurrent = [
            OBO + "BFO_" + i for i in ("0000040", "0000004", "0000002", "0000001",
                                      "0000015", "0000003")]
        goal = subclass(material, entity)
        self.assertEqual(direct.evaluate(goal).judgment, "U")
        self.assertEqual(view.evaluate(goal).judgment, "A")
        self.assertEqual(view.evaluate(subclass(material, continuant)).judgment, "A")
        self.assertEqual(view.evaluate(subclass(entity, material)).judgment, "U")
        self.assertEqual(view.evaluate(subclass(process, continuant)).judgment, "U")
        self.assertEqual(view.evaluate(subclass(process, entity)).judgment, "A")
        edge = subclass(material, independent)
        target = trace.warrants[edge][0].evidence[0]
        view.revise("checker", 1, "fixture withdrawal", (Audit("audit", target, "control"),))
        self.assertEqual(view.evaluate(goal).judgment, "U")
        self.assertEqual(view.evaluate(subclass(process, occurrent)).judgment, "A")
        self.assertEqual(view.evaluate(goal, 1).judgment, "A")
