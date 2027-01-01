"""Offline lifecycle fault controls. A temporary registry per case."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout, redirect_stderr
from hashlib import sha1
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest
from unittest.mock import patch

from rdflib import Graph, URIRef, BNode, Literal
from rdflib.namespace import RDF, RDFS, OWL

from experiments.e007.test_pipeline import example
from . import baseline, comparison, sources
from .__main__ import dispatch, parser, main
from .registry import Registry


class Trial(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.store = Registry(self.root)
        self.addCleanup(self.store.db.close)
        mock = patch.object(
            baseline, "controls", return_value="synthetic regression receipt"
        )
        mock.start()
        self.addCleanup(mock.stop)

    def call(self, command, token=None, store=None):
        args = vars(parser().parse_args(command.split()))
        args.pop("root")
        args.pop("run_id")
        return dispatch(store or self.store, args, token)

    def fixture(self, name, imports=()):
        entry, data = example(name, imports)
        entry.update(release="v1", commit="a" * 40, attribution="test fixture")
        entry["url"] = "https://example.org/" + entry["commit"] + "/" + name + ".owl"
        return entry, data

    def candidate(self, label="test", event=0):
        lock = self.call(
            "verify --manifest experiments/e007/manifest.json --cache .e007/bronze"
        )["lock"]
        return self.call(f"build --full --lock {lock} --name {label} --expect {event}")

    def authorize(self, name, event):
        proof = self.call(f"validate {name} --expect {event}")
        self.assertFalse(proof["scientific_admission"])
        return f"publish {name} --expect {event} --validation {proof['run']} --reason fixture"

    def test_rebuild_views_impact(self):
        result = self.candidate()
        self.assertEqual(self.store.current(), 0)
        self.assertEqual(self.call("replay test")["reproduced"], result["manifest"])
        m = self.call("inspect test")["contents"]
        self.assertEqual(len(m["views"]), 2)
        self.assertFalse(m["admitted"])
        dep = self.store.load(m["dependencies"])
        self.assertEqual(set(dep["coverage"]), set(dep["views"]))
        for route in dep["routes"]:
            impact = self.call("impact test --seed " + route["via"][0])
            self.assertIn(route["conclusion"], impact["affected"])
            self.assertTrue(impact["full_rebuild"])
            if len(impact["alternatives"]) > 1:
                self.assertEqual(len({x["view"] for x in impact["alternatives"]}), 1)
                break
        else:
            self.fail("expected multiple justification paths")

    def test_damaged_bytes_and_failed_validation(self):
        key = self.candidate()["manifest"]
        m = self.store.load(key)
        self.assertRaises(
            ValueError,
            self.call,
            "publish test --expect 0 --reason x --validation missing",
        )
        for ref in [m["silver"], m["dependencies"], key, *m["views"]]:
            p = self.store.path(ref)
            original = p.read_bytes()
            p.unlink()
            self.assertRaises(FileNotFoundError, self.call, "replay test")
            p.write_bytes(b"damaged")
            self.assertRaises(ValueError, self.call, "validate test --expect 0")
            p.unlink()
            p.write_bytes(original)
        self.assertEqual(self.store.current(), 0)
        self.assertEqual(
            len(self.store.rows("SELECT * FROM validations WHERE passed=0")), 5
        )

    def test_failing_controls_and_drift(self):
        self.candidate()
        with patch.object(
            baseline, "controls", side_effect=ValueError("bad regression")
        ):
            self.assertRaises(ValueError, self.call, "validate test --expect 0")
        with patch.object(baseline, "profile", return_value={}):
            self.assertRaises(ValueError, self.call, "replay test")
        cmd = self.authorize("test", 0)
        path = self.store.path(self.store.load(self.store.resolve("test"))["silver"])
        path.unlink()
        self.assertRaises(FileNotFoundError, self.call, cmd)
        self.assertEqual(self.store.current(), 0)

    def test_rollback_revocation_and_replay(self):
        a = self.candidate()["manifest"]
        self.call(self.authorize("test", 0))
        b = self.candidate("later", 1)["manifest"]
        self.assertNotEqual(a, b)
        self.assertEqual(self.store.load(b)["parent"], a)
        self.call(self.authorize("later", 1))
        self.call("rollback test --expect 2 --reason correction")
        self.call("replay later")
        self.assertEqual(self.store.active()["active"], a)
        self.call("revoke later --reason defective")
        self.assertRaises(
            ValueError, self.call, "rollback later --expect 3 --reason retry"
        )
        self.assertEqual(self.store.current(), 3)

    def test_concurrent_compare_and_swap(self):
        self.candidate()
        cmd = self.authorize("test", 0)
        gate = Barrier(2)

        def compete(token):
            peer = Registry(self.root)
            try:
                gate.wait(timeout=10)
                try:
                    self.call(cmd, token, peer)
                    return True
                except ValueError as e:
                    self.assertIn("stale", str(e))
                    return False
            finally:
                peer.db.close()

        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sorted(pool.map(compete, ["a", "b"])), [False, True])
        self.assertRaises(ValueError, self.call, cmd)
        self.assertEqual(self.store.current(), 1)

    def test_crash_either_side_of_commit(self):
        self.candidate()
        cmd = self.authorize("test", 0)
        with patch.object(baseline, "verify", side_effect=KeyboardInterrupt):
            self.assertRaises(KeyboardInterrupt, self.call, cmd, "activate")
        self.assertEqual(self.store.current(), 0)
        original = self.store.transition

        def lose_receipt(state, detail):
            if state == "done":
                raise KeyboardInterrupt()
            original(state, detail)

        with patch.object(self.store, "transition", lose_receipt):
            self.assertRaises(KeyboardInterrupt, self.call, "resume activate")
        self.assertEqual(self.store.current(), 1)
        self.call("cleanup activate")
        self.assertEqual(self.call("resume activate"), self.call(cmd, "activate"))
        self.assertEqual(len(self.call("history")["events"]), 1)
        self.assertRaises(ValueError, self.call, cmd + "2", "activate")

    def test_interrupted_build(self):
        with patch.object(baseline, "compile_full", side_effect=KeyboardInterrupt):
            self.assertRaises(KeyboardInterrupt, self.candidate)
        pending = self.call("status")["unfinished"][0]["id"]
        with self.store.lease(pending):
            self.assertRaises(ValueError, self.call, "cleanup " + pending)
        self.call("cleanup " + pending)
        self.assertEqual(self.call("resume " + pending)["name"], "test")
        self.assertEqual(self.store.current(), 0)

    def test_offline_closure_and_interrupted_transfer(self):
        e, data = self.fixture("a")
        child, other = self.fixture("b", [e["version"]])
        with patch.object(sources, "fetch", side_effect=[other, OSError("offline")]):
            self.assertRaises(
                OSError,
                self.store.execute,
                dict(entries=[child, e], online=True),
                sources.acquire_closure,
                "transfer",
            )
        self.assertEqual(self.store.read(child["sha256"]), other)
        with patch.object(sources, "fetch", return_value=data) as request:
            result = self.store.execute(None, sources.acquire_closure, "transfer")
            request.assert_called_once_with(e["url"])
        self.assertEqual(result["artifacts"], 2)
        self.assertRaises(
            ValueError,
            self.store.execute,
            dict(entries=[child]),
            sources.acquire_closure,
        )
        with patch.object(sources, "fetch", side_effect=AssertionError):
            self.assertEqual(
                self.store.execute(dict(entries=[child, e]), sources.acquire_closure)[
                    "lock"
                ],
                result["lock"],
            )

    def test_unreviewed_candidate(self):
        entry, data = self.fixture("module")
        with patch.object(sources, "fetch", return_value=data):
            key = self.store.execute(
                dict(entries=[entry], online=True), sources.acquire_closure
            )["lock"]
        self.call(f"build --lock {key} --full --name draft --expect 0")
        self.assertRaises(ValueError, self.call, "validate draft --expect 0")
        self.assertEqual(self.store.current(), 0)

    def test_discovery_and_explicit_pin(self):
        config = dict(
            repo="test/demo",
            credit="author",
            variants={"base": "a.owl"},
            default="base",
        )
        _, data = self.fixture("a")
        blob = sha1(b"blob %d\0" % len(data) + data).hexdigest()
        rel = dict(
            draft=False,
            prerelease=False,
            assets=[],
            tag_name="v1",
            published_at="2026-01-01T00:00:00Z",
        )
        listing = dict(
            truncated=False, tree=[dict(path="a.owl", sha=blob, type="blob")]
        )

        def scan(commit):
            with patch.object(sources, "api", side_effect=[[rel], dict(sha=commit)]):
                return self.store.execute(
                    dict(name="demo", config=config), sources.discover
                )

        self.assertEqual(scan("1" * 40)["added"], ["v1"])
        self.assertEqual(scan("1" * 40)["changed"], [])
        with (
            patch.object(sources, "api", return_value=listing),
            patch.object(sources, "fetch", return_value=data),
        ):
            self.assertRaises(
                ValueError, self.call, "acquire demo --release v1 --sha256 " + "0" * 64
            )
            item = self.call("acquire demo --release v1")
        self.assertEqual(scan("2" * 40)["changed"], ["v1"])
        self.assertEqual(self.call("acquire demo --release v1")["lock"], item["lock"])
        self.assertEqual(self.call("lock " + item["lock"])["artifacts"], 1)
        with patch.object(sources, "inventory", side_effect=OSError("incomplete page")):
            self.assertRaises(
                OSError,
                self.store.execute,
                dict(name="demo", config=config),
                sources.discover,
            )
        self.assertEqual(
            self.call("releases demo")["releases"]["v1"]["commit"], "2" * 40
        )
        self.assertEqual(self.store.current(), 0)

    def test_restore_verified_backup(self):
        item, data = self.fixture("isolated")
        key = item["sha256"]
        path = self.store.path(key)
        path.write_bytes(b"damaged")
        backup = self.root / "backup"
        backup.write_bytes(b"invalid")
        cmd = f"restore {key} --file {backup}"
        self.assertRaises(ValueError, self.call, cmd)
        self.assertEqual(path.read_bytes(), b"damaged")
        backup.write_bytes(data)
        self.call(cmd)
        self.assertEqual(self.store.read(key), data)
        self.assertEqual(self.store.current(), 0)

    def test_synthetic_approved_diamond(self):
        # Treat this single scoped graph as the reviewed fixture for this trial only.
        entry, data = self.fixture("diamond")
        with patch.object(sources, "fetch", return_value=data):
            lock = self.store.execute(
                dict(entries=[entry], online=True), sources.acquire_closure
            )["lock"]
        with patch.object(sources.bronze, "manifest", return_value=[entry]):
            built = self.call(f"build --full --expect 0 --name diamond --lock {lock}")
            reviewed = self.store.load(built["manifest"])
            dep = self.store.load(reviewed["dependencies"])
            self.assertTrue(dep["routes"])
            self.assertTrue(self.call("impact diamond")["full_rebuild"])
            self.assertEqual(
                self.call("replay diamond")["reproduced"], built["manifest"]
            )
        self.assertRaises(ValueError, self.call, "validate diamond --expect 0")

    def test_request_immutability(self):
        path = self.root / "lock"
        path.write_text('{"schema":0,"sources":[]}')
        self.assertRaises(
            ValueError, self.call, "verify --manifest " + str(path), "review"
        )
        path.write_text('{"schema":1,"sources":[]}')
        with self.assertRaisesRegex(ValueError, "input changed"):
            self.call("resume review")

    def test_identifier_safety(self):
        self.assertRaises(ValueError, self.store.path, "../parent")
        self.assertRaises(ValueError, self.call, "resume ../out")
        self.assertRaises(ValueError, self.call, "cleanup ../out")

    def test_unsupported_and_incomplete_coverage(self):
        entry, data = self.fixture("module")
        rows = sources.silver.compile_module([(entry, data)])
        self.assertRaises(ValueError, baseline.index, rows + rows, [entry])
        missing = [r for r in rows if r["kind"] != "triple"]
        self.assertRaises(ValueError, baseline.index, missing, [entry])
        self.assertRaises(
            ValueError,
            self.store.execute,
            dict(entries=[dict(entry, sha256="Q" * 64)]),
            sources.acquire_closure,
        )

    def test_historical_mismatch_fails_closed(self):
        with patch.object(sources, "fetch", return_value=b"unreviewed contents"):
            self.assertRaises(ValueError, self.call, "historical v2026-07-31 --fetch")
        self.assertEqual(self.store.rows("SELECT * FROM pins"), [])
        self.assertEqual(self.store.current(), 0)

    def test_repeated_build_and_wrong_receipt(self):
        one = self.candidate()
        second = self.candidate()
        self.assertNotEqual(one["run"], second["run"])
        self.assertEqual(one["manifest"], second["manifest"])
        command = self.authorize("test", 0)
        # A different pinned subset is an eligible control but needs its own receipt.
        full = self.store.load(one["manifest"])
        entries = self.store.load(full["lock"])["sources"]
        lock = self.store.execute(dict(entries=entries[:1]), sources.acquire_closure)[
            "lock"
        ]
        self.call(f"build --name other --full --expect 0 --lock {lock}")
        self.assertRaises(
            ValueError, self.call, command.replace("publish test", "publish other")
        )
        self.call(command)
        self.assertEqual(self.store.current(), 1)

    def test_tag_history_and_semantic_admission_are_separate(self):
        self.candidate()
        self.call(self.authorize("test", 0))
        state = self.store.active()
        with patch.object(
            sources, "inventory", return_value=dict(config={}, releases={})
        ):
            self.store.execute(dict(name="fixture", config={}), sources.discover)
        self.assertEqual(self.store.active(), state)

    def test_json_exit_codes(self):
        with redirect_stdout(StringIO()) as out, redirect_stderr(StringIO()) as err:
            self.assertEqual(main(["--root", str(self.root), "status"]), 0)
            self.assertEqual(json.loads(out.getvalue())["event"], 0)
            self.assertEqual(main(["--root", str(self.root), "inspect", "absent"]), 1)
            self.assertIn("error", json.loads(err.getvalue()))


class Changes(unittest.TestCase):
    def test_anonymous_renaming_and_constraint_change(self):
        item = URIRef("urn:item")

        def make(value):
            g = Graph()
            b = BNode()
            g.add((item, RDFS.subClassOf, b))
            g.add((b, OWL.someValuesFrom, URIRef(value)))
            return g

        self.assertTrue(
            comparison.compare_graphs(make("urn:x"), make("urn:x"))["graph_equal"]
        )
        review = comparison.compare_graphs(make("urn:x"), make("urn:y"))["changes"][
            str(item)
        ]
        self.assertTrue(review["constraint_change"])

    def test_replacement_role_and_definition(self):
        x, y = URIRef("urn:x"), URIRef("urn:y")
        a, b = Graph(), Graph()
        a.add((x, RDF.type, OWL.Class))
        b.add((x, RDF.type, OWL.NamedIndividual))
        b.add((x, OWL.deprecated, Literal(True)))
        b.add((x, comparison.REPLACED, y))
        b.add((x, comparison.DEFINITION, Literal("new")))
        b.add((y, RDF.type, OWL.Class))
        report = comparison.compare_graphs(a, b)
        self.assertEqual(report["added"], [str(y)])
        self.assertTrue(
            {"roles", "deprecated", "replacement", "definition"}
            <= report["changes"][str(x)].keys()
        )
        self.assertFalse(report["admission"])
