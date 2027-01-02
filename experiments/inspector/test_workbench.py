"""Opt-in local release controls. Only disposable histories receive writes."""
from contextlib import closing
import json
from pathlib import Path
import shutil
import sqlite3
import tempfile
import unittest

from .workbench import BASE, CHILD, DEMO, PROOF, Reader, Workbench


@unittest.skipUnless(BASE.exists() and CHILD.exists(), "requires verified local releases")
class WorkbenchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work = Workbench()
        cls.addClassCleanup(cls.work.close)

    def ask(self, command, **options):
        response = self.work.query(dict(command=command, **options))
        self.assertLess(len(json.dumps(response)), 256 * 1024)
        return response["result"]

    def test_history(self):
        for event, status in [(1,"withheld"),(2,"accepted"),(5,"accepted")]:
            response = self.work.query(dict(command="convert 100 cm to m",event=event))
            self.assertEqual(response["result"]["status"], status)
            self.assertEqual(response["identity"]["receipt"], PROOF if event == 5 else None)
            self.assertEqual(response["identity"]["active"]["event"],5)
        self.assertEqual(self.ask("events")["events"][-1]["passed"],1)
        self.assertEqual(self.ask("convert 100 cm to m")["output"]["value"],"1")

    def test_parent_bound_readers(self):
        reports = json.loads(DEMO.read_bytes())[:1]
        for event, expected in ((1,"unknown"),(2,"supported")):
            view, _ = self.work.select(event)
            runs = self.work.child.rows("SELECT id, result FROM runs WHERE state='done'")
            proofs = [r["id"] for r in runs if json.loads(r["result"]).get("parent") == view.key
                      and json.loads(r["result"]).get("passed") is True]
            self.assertEqual(len(proofs),1)
            with closing(Workbench(proof=proofs[0])) as reader:
                response = reader.query(dict(command="measure",reports=reports,event=event,
                                             mode="evaluate",unit="m"))
                self.assertEqual(response["result"]["status"],expected)
                self.assertIsNone(reader.query(dict(command="check"))["identity"]["receipt"])

    def test_inventory(self):
        r = self.ask("coverage")
        self.assertEqual(r["acquired"]["distinct_subjects"],6572)
        self.assertEqual(r["named_statements"],120077)
        self.assertEqual(r["mappings"]["accepted"],55)
        self.assertEqual(r["mappings"]["deferred"],2886)
        self.assertEqual(r["mappings"]["unknown"],4)
        self.assertEqual(r["deprecated_descriptions"],2)
        self.assertEqual(r["metrology"]["interpretations"],41)
        self.assertEqual(len(self.ask("rules")["interpretations"]["items"]),10)
        self.assertFalse(self.ask("search nonexistent-a3c7")["items"])
        self.assertEqual(len(self.ask("search electron")["items"]),10)
        self.assertEqual(self.ask("search unit inch")["items"][0]["label"],"IN")

    def test_ambiguity_and_properties(self):
        options = self.ask("convert 1 a to m")["choices"]
        self.assertGreater(len(options), 1)
        self.assertIn("status", self.ask(options[0]["command"]))
        self.assertGreater(self.ask("search property symbol")["total"], 0)
        self.assertIn("distinct_named_predicates", self.ask("coverage"))

    def test_source_pages(self):
        result = self.ask("describe metre")
        self.assertIn("base unit",result["testimony"][0]["description"][0])
        self.assertTrue(result["publishers"][0]["sha256"])
        ledger = self.work.window[1].store.load(
            self.work.window[1].data["sources"]["qudt"]["statements"])
        rows = []
        while True:
            p = result["statements"]
            rows.extend([r["predicate"],r["object"]] for r in p["items"])
            if not p["next"]:
                break
            result = self.ask("describe "+result["subject"],offset=p["next"])
        self.assertCountEqual(rows,ledger[result["subject"]])
        self.assertTrue(any("quantityKind" in pred or "QuantityKind" in pred for pred,_ in rows))

    def test_precision_and_refusal(self):
        for cmd, value in [("1 mg to kg","1/1000000"),("1 ms to s","1/1000"),
                           ("1/3 cm to m as Length","1/300")]:
            self.assertEqual(self.ask("convert "+cmd)["output"]["value"],value)
        for cmd in ["1 m to s","1 in to m","1 m to m as Time"]:
            self.assertEqual(self.ask("convert "+cmd)["status"],"withheld")
        for cmd in ["1 MG to kg","1/0 m to m","1e3 m to m","NaN cm to m","1.2.3 cm to m"]:
            with self.assertRaises(ValueError):
                self.ask("convert "+cmd)

    def test_synthetic(self):
        rows = json.loads(DEMO.read_bytes())
        def evaluate(mode, **options):
            count = 2 if mode in ("difference","compare") else 1
            return self.ask("measure",reports=rows[:count],mode=mode,unit="m",**options)
        scaled = evaluate("scale")
        self.assertEqual(scaled["evidence"],"unevaluated")
        result = evaluate("evaluate")
        self.assertEqual(result["status"],"supported")
        out = result["output"]
        self.assertEqual((out["value"],out["uncertainty"]["width"],out["resolution"]),
                         ("123/1000","1/2000","1/10000"))
        self.assertEqual(evaluate("compare")["status"],"undetermined")
        model = dict(scope=self.ask("scope",reports=rows)["scope"],basis="synthetic control",
                     covariance="0",complete=True,sensitivities=["1","-1"],assumptions=["linear"])
        self.assertEqual(evaluate("difference",model=model)["output"]["variance"],"1/3200000")
        model["complete"] = False
        self.assertNotIn("output", evaluate("difference",model=model))
        rows[0].pop("calibration")
        self.assertNotIn("output",evaluate("evaluate"))
        self.assertEqual(evaluate("scale")["status"],"accepted")
        rows[0]["reading"]["value"]=1.23
        with self.assertRaises(ValueError):
            evaluate("evaluate")

    def test_capabilities(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "absent"
            with self.assertRaises(sqlite3.Error):
                Reader(path)
            self.assertFalse(path.exists())
            with closing(Workbench(child=path)) as w:
                self.assertIsNone(w.query(dict(command="coverage"))["identity"]["receipt"])
            with closing(Workbench(proof="bad")) as w:
                self.assertIsNone(w.query(dict(command="coverage"))["identity"]["receipt"])
            with closing(Workbench(base=CHILD)) as w:
                with self.assertRaises(ValueError):
                    w.query(dict(command="coverage"))
        with self.assertRaises(sqlite3.OperationalError):
            self.work.base.db.execute("CREATE TEMP TABLE blocked(a)")

    def test_live_guards(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "copy"
            shutil.copytree(BASE,copy)
            with closing(Workbench(base=copy)) as w, closing(sqlite3.connect(copy/"history.sqlite")) as writer:
                cmd = dict(command="convert 100 cm to m")
                before = w.query(cmd)["identity"]
                writer.execute("INSERT INTO events SELECT 6,'control',action,manifest,5,validation,reason,at FROM events WHERE seq=1")
                writer.commit()
                with self.assertRaises(ValueError):
                    w.query(dict(cmd,identity=before))
                self.assertEqual(w.query(cmd)["result"]["status"],"withheld")
                prior = w.query(dict(cmd,event=5))["identity"]
                writer.execute("INSERT INTO revoked(manifest,reason,run) VALUES(?,?,?)",
                               (prior["manifest"],"copy only","control"))
                writer.commit()
                with self.assertRaises(ValueError):
                    w.query(dict(cmd,event=5,identity=prior))
                self.assertEqual(w.query(cmd)["identity"]["event"],6)

    def test_invalid_and_incomplete(self):
        for options in [dict(offset=-1),dict(event=True),dict(command="publish"),
                        dict(command="x"*2049),dict(event=9999),dict(command="describe")]:
            with self.assertRaises((ValueError, KeyError)):
                self.work.query(dict({"command":"coverage"},**options))
        first = self.ask("search unit")
        self.assertEqual(len(first["items"]),10)
        self.assertTrue(first["next"])
        self.assertFalse(set(i["iri"] for i in first["items"]) &
                         set(i["iri"] for i in self.ask("search unit",offset=10)["items"]))

    def test_child_refresh(self):
        with tempfile.TemporaryDirectory() as root:
            copy = Path(root)/"copy"
            shutil.copytree(CHILD,copy)
            with closing(Workbench(child=copy)) as w, closing(sqlite3.connect(copy/"history.sqlite")) as writer:
                expected = w.query(dict(command="check"))["identity"]
                self.assertTrue(expected["receipt"])
                writer.execute("UPDATE runs SET state='invalidated' WHERE id=?",(PROOF,))
                writer.commit()
                with self.assertRaises(ValueError):
                    w.query(dict(command="check",identity=expected))
                self.assertIsNone(w.query(dict(command="check"))["identity"]["receipt"])


class TransportTests(unittest.TestCase):
    def setUp(self):
        import subprocess
        import sys
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.server = subprocess.Popen(
            [sys.executable,"-B","-m","experiments.inspector.service",
             ".e007/real-validated.sqlite","--port","0","--science",self.temp.name],
            stdout=subprocess.PIPE, text=True)
        self.addCleanup(self.server.stdout.close)
        self.addCleanup(self.server.wait,5)
        self.addCleanup(self.server.terminate)
        self.url = self.server.stdout.readline().strip()
        self.assertTrue(self.url.startswith("http://127.0.0.1:"))

    def send(self, data, **headers):
        import http.client
        with closing(http.client.HTTPConnection(self.url.split("/")[2],timeout=5)) as conn:
            attrs = {"Origin":self.url[:-1],"X-Workbench":"1","Content-Type":"application/json"}
            conn.request("POST","/work",data,{**attrs,**headers})
            response = conn.getresponse()
            return response.status,response.read()

    def test_rejections(self):
        payload = '{"command":"help"}'
        for attrs in [dict(Origin="https://invalid.test"),dict(Host="localhost"),
                      {"X-Workbench":"0"},{"Sec-Fetch-Site":"cross-site"}]:
            self.assertEqual(self.send(payload,**attrs)[0],403)
        self.assertEqual(self.send("a"*32769)[0],413)
        self.assertEqual(self.send(payload,**{"Content-Type":"text/plain"})[0],400)
        self.assertIn("error",json.loads(self.send("[]")[1]))

    @unittest.skipUnless(Path(".e007/real-validated.sqlite").is_file(),"requires frozen index")
    def test_degraded(self):
        from urllib.request import urlopen
        status, body = self.send('{"command":"coverage"}')
        self.assertEqual(status,200)
        self.assertIn("error",json.loads(body))
        self.assertNotIn(self.temp.name.encode(),body)
        self.assertEqual(list(Path(self.temp.name).iterdir()),[])
        with urlopen(self.url+"api?op=sources",timeout=4) as res:
            self.assertTrue(json.load(res)["sources"])
