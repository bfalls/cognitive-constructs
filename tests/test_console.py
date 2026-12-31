"""Check the evaluation adapter against external labels and kernel explanations."""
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
        self.enter(*sample.read_text().splitlines())
        for claim, timeline in ((below, {1: "A", 2: "C", 3: "A"}),
                                (alert, {1: "A", 2: "U", 3: "A"}),
                                (lead(1400), {5: "A", 7: "C", 8: "R"}),
                                (lost, {6: "A", 7: "U", 8: "U"})):
            for tick, expected in timeline.items():
                self.assertEqual(self.session.kernel.evaluate(claim, tick).judgment, expected)

