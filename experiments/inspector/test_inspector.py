"""Bounded API controls with real publisher data and separate degree pressure."""
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from experiments.e007.bronze import acquire, manifest
from experiments.e007.silver import OBO, compile_module, publish
from .catalog import build, detail, edge
from .service import Catalog, Limits


class Projection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        folder = Path(cls.temp.name)
        rows = compile_module(acquire(Path(".e007/bronze"), manifest()))
        cls.triples = {r["id"]:r for r in rows if r["kind"] == "triple"}
        publish(rows, folder / "silver.jsonl")
        build(folder / "pair.sqlite", silver=folder / "silver.jsonl")
        cls.view = Catalog(folder / "pair.sqlite", Limits(page=2))

    def pages(self, **params):
        page = self.view.query(params)
        while True:
            self.assertLessEqual(len(page["items"]), 2)
            yield from page["items"]
            if not page["next"]:
                break
            page = self.view.query(dict(params, after=page["next"]))

    def test_comparison_and_context(self):
        key = OBO + "BFO_0000066"
        for source, inverse in (("bfo", "0000183"), ("ro", "0000067")):
            found = list(self.pages(op="search", src=source, q="occurs in"))
            self.assertIn(key, [item["id"] for item in found])
            self.assertEqual(found[0]["review"]["status"], "unresolved")
            data = list(self.pages(op="detail", src=source, id=key, tab="outgoing"))
            self.assertTrue(any(inverse in r["terms"][2] for r in data))
            self.assertTrue(all(self.triples[r["id"]] == r for r in data))
            unmatched = list(self.pages(op="detail", src=source, id=key, tab="deferred"))
            self.assertTrue(unmatched)
            self.assertFalse(self.view.query(dict(op="graph", src=source, id=key))["edges"])
            self.assertTrue(list(self.pages(op="detail", src=source, id=OBO + "BFO_" + inverse,
                                           tab="incoming")))

    def test_bad_projection(self):
        path = Path(self.temp.name)
        rows = (path / "silver.jsonl").read_text().splitlines()
        broken = path / "bad.jsonl"
        broken.write_text("\n".join(rows[:-1]))
        with self.assertRaises(ValueError):
            build(path / "rejected.sqlite", silver=broken)
        self.assertFalse((path / "rejected.sqlite").exists())

    def test_recorded_alternatives(self):
        view = Catalog(Path(self.temp.name)/"pair.sqlite", Limits(hops=3))
        params = dict(op="proof", src="bfo", id=OBO+"BFO_0000040", target=OBO+"BFO_0000001")
        page = view.query(dict(params, hops=3))
        self.assertFalse(page["gaps"])
        self.assertEqual(len(page["nodes"][0]["routes"]), 2)
        self.assertEqual(len([n for n in page["nodes"] if "rule" in n]), 4)
        evidence = [r["evidence"] for n in page["nodes"] for r in n.get("routes", [])
                    if "evidence" in r]
        self.assertEqual(len(evidence), 3)
        self.assertTrue(all(e in self.triples for e in evidence))
        self.assertIn("hop limit", view.query(params)["gaps"])
        with self.assertRaises(ValueError):
            view.query(dict(params, hops=4))
        limited = Catalog(Path(self.temp.name)/"pair.sqlite", Limits(nodes=2, edges=1))
        self.assertIn("graph limit", limited.query(params)["gaps"])
        self.assertIn("warrant page limit", self.view.query(params)["gaps"])

    def test_no_inferred_property_proof(self):
        for src in ("bfo", "ro"):
            page = self.view.query(dict(op="proof", src=src, id=OBO+"BFO_0000066",
                                        target=OBO+"BFO_0000040"))
            self.assertTrue(page["gaps"])
            self.assertFalse(page["edges"])


    def test_paths(self):
        key = OBO + "BFO_0000040"
        direct = self.view.query(dict(op="graph", src="bfo", id=key, mode="direct"))
        derived = self.view.query(dict(op="graph", src="bfo", id=key, mode="derived"))
        self.assertEqual({e["parent"] for e in direct["edges"]}, {OBO+"BFO_0000004"})
        self.assertIn(OBO+"BFO_0000001", {e["parent"] for e in derived["edges"]})
        grounds = list(self.pages(op="detail", src="bfo", id=key, tab="grounds"))
        self.assertTrue(any(len(g.get("premises", [])) == 2 for g in grounds))
        self.assertTrue(any(g.get("evidence") in self.triples for g in grounds))
        self.assertEqual(list(self.pages(op="detail", src="bfo", id=key, tab="quarantined")), [])
        for s in self.view.query(dict(op="sources"))["sources"]:
            self.assertEqual(s["tick"], 1)
            self.assertIn(s["sha256"], {m["sha256"] for m in manifest()})


class LimitsTest(unittest.TestCase):
    def test_shared_child_and_cycle(self):
        with TemporaryDirectory() as d:
            path = Path(d)/"cycle.sqlite"
            build(path, size=3)
            child, other = "n000000001", "n000000002"
            with sqlite3.connect(path) as db:
                edge(db, "synthetic", child, other, "direct")
                edge(db, "synthetic", other, child, "direct")
                detail(db, "synthetic", child, "grounds", "loop",
                       dict(target=other, rule="loop", premises=[[child, other]]))
            db.close()
            view = Catalog(path)
            args = dict(src="synthetic", id=child, hops=2)
            graph = view.query(dict(args, op="graph"))
            self.assertEqual({e["parent"] for e in graph["edges"] if e["child"] == child},
                             {other, "root"})
            self.assertEqual(len(graph["nodes"]), 3)
            proof = view.query(dict(args, op="proof", target=other))
            self.assertEqual(len(proof["nodes"]), 2)
            self.assertEqual(len(proof["edges"]), 2)
            self.assertTrue(proof["gaps"])

    def test_windows(self):
        with TemporaryDirectory() as d:
            path = Path(d)/"star.sqlite"
            build(path, size=31)
            with sqlite3.connect(path) as db:
                for i in range(8):
                    detail(db, "synthetic", "root", "quarantined", str(i), {"item":i})
            db.close()
            view = Catalog(path, Limits(nodes=5, edges=3, page=3, hops=1))
            params = dict(op="graph", src="synthetic", id="root", side="children")
            for override in (dict(hops="2"), dict(hops="-1"), dict(mode="unlicensed"),
                             dict(side="bad"), dict(src="unknown")):
                with self.assertRaises(ValueError):
                    view.query(dict(params, **override))
            children = []
            while True:
                result = view.query(params)
                self.assertEqual(view.query(params), result)
                self.assertLessEqual(len(result["nodes"]), 5)
                self.assertLessEqual(len(result["edges"]), 3)
                children.extend(e["child"] for e in result["edges"])
                if not result["next"]:
                    self.assertTrue(result["partial"])
                    break
                self.assertTrue(result["truncated"])
                params["after"] = result["next"]
            self.assertEqual(len(set(children)), 31)
            self.assertEqual(children, sorted(set(children)))
            for op in ("detail", "search"):
                params = dict(op=op, src="synthetic", q="Item", id="root", tab="quarantined")
                items = []
                while True:
                    result = view.query(params)
                    self.assertLessEqual(len(result["items"]), 3)
                    items.extend(result["items"])
                    if not result["next"]:
                        break
                    params["after"] = result["next"]
                self.assertEqual(len(items), 8 if op == "detail" else 31)
            tight = Catalog(path, Limits(nodes=2, edges=5))
            page = tight.query(dict(op="graph",src="synthetic",id="root",side="children"))
            self.assertEqual(len(page["nodes"]), 2)
            self.assertTrue(page["truncated"])
