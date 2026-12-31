"""Check the evaluation adapter against external labels and kernel explanations."""
from dataclasses import replace
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import unittest

from experiments.console import Session
from experiments.fixtures import alert, below, lead, lost


class ConsoleTests(unittest.TestCase):
    def setUp(self):
        self.session = Session()

    def enter(self, *lines):
        output = StringIO()
        with redirect_stdout(output):
            for line in lines:
                self.session.execute(line)
        return output.getvalue()

    def test_empty_then_new_ranges_and_reversal(self):
        self.enter("", "  ", "help")
        self.assertEqual(self.session.latest, 0)
        self.assertFalse(self.session.snapshot().records)
        self.enter("probe B -4.7 9")
        self.assertIn("freeze alert at T9: accepted", self.enter("why alert 9"))
        self.enter("probe A 0.1 9")
        result = self.enter("why below 9")
        self.assertIn("conflicted", result)
        self.assertIn("upper bound -4.6 < 0", result)
        self.assertIn("lower bound 0.0 >= 0", result)
        self.assertIn("Eligible report 2", result)
        self.assertIn("blocked", self.enter("why alert 9"))
        self.enter("withdraw 2 broken")
        self.assertIn("freeze alert at T9: accepted", self.enter("why alert 9"))
        self.assertIn("Report 2 excluded", self.enter("why below 9"))
        self.enter("restore 2")
        self.assertEqual(self.enter("why below 9").splitlines()[1:], result.splitlines()[1:])
        self.assertIn("unknown", self.enter("why below 1"))
        self.enter("probe A -0.1 10")
        self.assertIn("spans zero", self.enter("why below 10"))

    def test_custom_score_and_history(self):
        self.enter("score 09:09 22 17")
        reason = self.enter("why lead 09:09")
        self.assertIn("22 > 17", reason)
        self.assertIn("R1", reason)
        self.assertIn("unknown", self.enter("why lead 09:10"))
        self.enter("score 09:09 10 17")
        self.assertIn("conflicted", self.enter("why lead 09:09"))
        self.enter("withdraw 1 correction")
        self.assertIn("10 <= 17", self.enter("why lead 09:09"))
        self.enter("back", "back")
        self.assertEqual(self.enter("why lead 09:09"), reason)
        with self.assertRaises(ValueError):
            self.enter("score 09:09 3 9")
        self.enter("forward", "latest")
        self.assertIn("rejected", self.enter("why score 09:09 22 17"))
        self.assertIn("invalidated", self.enter("evidence"))
        self.assertEqual(self.session.latest, 3)

    def test_witness_cycle(self):
        self.enter("score 14:00 20 1", "observe 14:00 yes", "withdraw 1")
        self.assertIn("Eligible report 2", self.enter("why advantage"))
        self.enter("withdraw 2")
        self.assertIn("cannot support itself", self.enter("why lead 14:00"))

    def test_invalid_inputs_are_atomic(self):
        for line in ("probe A nan", "probe A 0.01", "probe C 1", "probe B 1 0",
                     "score 14:60 1 2", "score 10:00 -1 0", "why 0", "go 1",
                     "withdraw 8", "back", "observe 09:45 maybe"):
            with self.subTest(line=line), self.assertRaises(ValueError):
                self.enter(line)
        self.assertEqual(len(self.session.kernel.history()), 1)

    def test_sample(self):
        sample = Path(__file__).parents[1] / "experiments" / "sample.txt"
        viewed = []
        for line in sample.read_text().splitlines():
            self.enter(line)
            if line in ("back", "forward", "latest") or line.startswith("go "):
                viewed.append(self.session.tick)
        self.assertEqual(viewed, [2, 3, 6, 7, 6, 22, 54, 55, 33, 55])
        self.assertEqual(self.session.latest, 56)
        evaluate = self.session.kernel.evaluate
        for claim, start, labels in (
                (replace(below, time=2), 9, "ACRUACAC"),
                (lead(1400), 17, "CCCACRCAAAAAUR"),
                (lead(1500), 31, "AC"),
                (replace(below, time=3), 52, "ACACC"),
                (replace(alert, time=3), 52, "AUAUU")):
            for tick, label in enumerate(labels, start):
                with self.subTest(claim=claim, tick=tick):
                    self.assertEqual(evaluate(claim, tick).judgment, label)
        for time in (1415, 1445):
            self.assertEqual(evaluate(lead(time)).judgment, "U")
        self.assertEqual(evaluate(below).judgment, "A")
        self.assertEqual(evaluate(lead(1430)).judgment, "R")
        self.enter("go 28")
        self.enter("why lead 14:00")
        routes = evaluate(lead(1400), self.session.tick).snapshot.trace.warrants[lead(1400)]
        self.assertIn(("23",), [r.evidence for r in routes])
        self.assertEqual(evaluate(lost, 28).judgment, "A")
        self.assertEqual(evaluate(lost, 29).judgment, "U")
        self.enter("forward")
        self.assertEqual(evaluate(lead(1400), self.session.tick).judgment, "U")
        self.enter("latest")
        for claim, timeline in ((below, {1: "A", 2: "C", 3: "A"}),
                                (alert, {1: "A", 2: "U", 3: "A"}),
                                (lead(1400), {5: "A", 7: "C", 8: "R"}),
                                (lost, {6: "A", 7: "U", 8: "U"})):
            for tick, expected in timeline.items():
                self.assertEqual(self.session.kernel.evaluate(claim, tick).judgment, expected)


    def test_incomplete_query_and_pending_revision(self):
        from src.kernel import Kernel, Incomplete
        from experiments.fixtures import probes

        self.session.kernel = Kernel(replace(probes(), budget=0))
        text = self.enter("why score 14:00 1 0")
        self.assertIn("incomplete", text)
        self.assertNotIn("unknown", text)

        self.session.kernel = Kernel(probes())
        self.enter("probe A -2.0", "probe A -2.0")
        snapshot = self.session.snapshot()
        # Publish an exact-limit policy covering the current inputs only.
        limit = replace(snapshot.policy, budget=snapshot.trace.work)
        tick = self.session.kernel.revise("steward", 2, "cap", policy=limit)
        self.session.tick = self.session.latest = tick
        with self.assertRaises(Incomplete):
            self.enter("probe B 3.0 7")
        for command in ("show", "why below 1", "why 1"):
            output = self.enter(command)
            self.assertIn("incomplete", output)
            for stale in ("accepted", "rejected", "Eligible report", "unknown", "conflicted"):
                self.assertNotIn(stale, output)
        self.enter("back")
        self.assertIn("accepted", self.enter("why below 1"))
        self.assertIn("incomplete", self.enter("latest"))
