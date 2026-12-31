"""E-003. The evaluator knows which witnesses actually observed the gate."""
from dataclasses import replace
import unittest

from experiments.fixtures import below, probes, reading, report
from src.kernel import Audit, Claim, Concept, Incomplete, Kernel, Policy, Rule, Source


OPEN = Claim("open", "gate", 1)
CLOSED = OPEN.opposite()


def gate(*sources):
    return Policy((Concept("open", ("gate",), level=1),), sources, ())


def observation(name, atom=OPEN):
    return report(name, name, atom)


class Consensus(unittest.TestCase):
    def test_repetition_at_a_dispute(self):
        # One contrary measurement qualifies on its own under the probe policy.
        store = Kernel(probes())
        start = 0
        for tick, count in enumerate((1, 20, 21, 100, 10_000)):
            batch = [replace(reading("A", -20), id=str(i)) for i in range(start, count)]
            if not start:
                batch.append(reading("B", 30))
            store.revise("steward", tick, "repeat", batch)
            answer = store.evaluate(below)
            self.assertEqual(answer.judgment, "C")
            trace = answer.snapshot.trace
            self.assertEqual(len(trace.support[reading("A", -20).claim]), count)
            self.assertEqual(len(trace.support[below.opposite()]), 1)
            self.assertNotIn(below, trace.warrants)
            start = count

    def test_protected_conflict(self):
        store = Kernel(gate(*(Source(i, i, ("open",)) for i in "abcd")))
        store.revise("steward", 0, "two witnesses on each side",
                     (observation("a"), observation("b"), observation("c", CLOSED),
                      observation("d", CLOSED)))
        start = 1
        for tick, count in enumerate((1, 20, 21, 100, 10_000), 1):
            if count > start:
                store.revise("a", tick - 1, "repeat", tuple(
                    replace(observation("a"), id=str(i)) for i in range(start, count)))
            answer = store.evaluate(OPEN)
            self.assertEqual(answer.judgment, "C")
            self.assertEqual(len(answer.snapshot.trace.support[OPEN]), count)
            self.assertEqual(len(answer.snapshot.trace.support[CLOSED]), 1)
            start = count

    def test_eleven_relays_and_opinions(self):
        names = tuple(str(i) for i in range(11))
        sources = tuple(Source(i, i, ("open",)) for i in (*names, "original", "observer"))
        # Agreement and speculation lack permission to supply observations.
        policy = gate(*sources, Source("agreement", "vote", ()), Source("opinion", "guess", ()))
        store = Kernel(policy)
        copies = tuple(replace(observation(i), copied_from="original") for i in names)
        store.revise("steward", 0, "testimony",
                     (observation("original"), *copies, observation("agreement"), observation("opinion")))
        answer = store.evaluate(OPEN)
        self.assertEqual(answer.judgment, "U")
        checks = answer.snapshot.trace.checks
        self.assertEqual({checks[i][0] for i in names}, {"original"})
        for name in ("agreement", "opinion"):
            self.assertEqual(checks[name][1], "outside policy")
        store.revise("observer", 1, "separate inspection", (observation("observer"),))
        trace = store.evaluate(OPEN).snapshot.trace
        self.assertEqual(len(trace.warrants[OPEN]), 12)
        self.assertTrue(all("observer" in route.evidence for route in trace.warrants[OPEN]))
        store.revise("checker", 2, "disqualified", (Audit("audit", "observer", "wrong gate"),))
        self.assertEqual(store.evaluate(OPEN).judgment, "U")

    def test_partial_overlap_and_disjoint_pair(self):
        policy = gate(Source("a", "A", ("open",), upstream=("B",)),
                      Source("c", "C", ("open",), upstream=("B",)),
                      Source("d", "D", ("open",), upstream=("E",)),
                      Source("relay", "relay", ("open",), upstream=("E",)))
        store = Kernel(policy)
        relay = replace(observation("relay"), copied_from="a")
        store.revise("steward", 0, "shared B", (observation("a"), observation("c"), relay))
        self.assertEqual(store.evaluate(OPEN).judgment, "U")
        store.revise("d", 1, "independent of A and C, shares E with relay", (observation("d"),))
        answer = store.evaluate(OPEN)
        self.assertEqual(answer.judgment, "A")
        self.assertEqual({p.evidence for p in answer.snapshot.trace.warrants[OPEN]},
                         {("a", "d"), ("c", "d")})
        with self.assertRaises(ValueError):
            store.revise("steward", 2, "erase B", policy=replace(policy, sources=tuple(
                replace(s, upstream=()) for s in policy.sources)))

    def test_late_discovery(self):
        # The evaluator knows B copied A. Initially the kernel has no such link.
        store = Kernel(gate(Source("a", "A", ("open",)), Source("b", "B", ("open",))))
        store.revise("steward", 0, "assumed independent", (observation("a"), observation("b")))
        self.assertEqual(store.evaluate(OPEN).judgment, "A")
        with self.assertRaises(PermissionError):
            store.revise("a", 1, "rumor", (Audit("x", "b", "copied"),))
        store.revise("checker", 1, "confirmed relay", (Audit("x", "b", "copied a"),))
        corrected = replace(observation("b"), id="linked", copied_from="a")
        store.revise("b", 2, "correct attribution", (corrected,))
        self.assertEqual(store.evaluate(OPEN).judgment, "U")
        self.assertEqual(store.evaluate(CLOSED).judgment, "U")
        self.assertEqual(store.evaluate(OPEN, 1).judgment, "A")
        store.revise("checker", 3, "withdraw original", (Audit("y", "a", "bad reading"),))
        self.assertEqual(store.evaluate(OPEN).snapshot.trace.checks["linked"][1], "upstream excluded")

    def test_pending_dispute(self):
        policy = probes()
        store = Kernel(policy)
        store.revise("steward", 0, "initial", (reading("A", -20),))
        used = store.history()[-1].trace.work
        # A dispute can shorten closure. Exceed the old limit on records alone.
        contrary = tuple(replace(reading("B", 30), id=str(i)) for i in range(used + 1))
        with self.assertRaises(Incomplete):
            store.revise("steward", 1, "challenge", contrary, policy=replace(policy, budget=used))
        self.assertEqual(store.evaluate(below).judgment, "incomplete")
        self.assertEqual(store.evaluate(below, 1).judgment, "A")
        store.revise("steward", 1, "retry", contrary, policy=policy)
        self.assertEqual(store.evaluate(below).judgment, "C")

    def test_scoped_counterexample(self):
        # Fixed domain: every token in tray 1 passed at inspection 7.
        universal = Claim("all_passed", "tray1", 7)
        failed = Claim("failed", "token", 7)
        member = Claim("in_tray1", "token", 7)
        rule = Rule("exception", (failed, member), universal.opposite())
        concepts = (Concept("all_passed", ("tray1",)), Concept("failed", ("token",)),
                    Concept("in_tray1", ("token",)))
        policy = Policy(concepts, (Source("lab", "lab", ("failed", "in_tray1")),
                                   Source("teacher", "teacher", ("all_passed",))), (rule,))
        store = Kernel(policy)
        store.revise("lab", 0, "failed test", (report("f", "lab", failed),
                     report("other", "lab", replace(member, time=8))))
        self.assertEqual(store.evaluate(universal).judgment, "U")
        store.revise("lab", 1, "confirmed membership", (report("m", "lab", member),))
        result = store.evaluate(universal)
        self.assertEqual(result.judgment, "R")
        self.assertEqual(result.snapshot.trace.warrants[universal.opposite()][0].rule, rule)
        store.revise("teacher", 2, "contrary assertion", (report("t", "teacher", universal),))
        self.assertEqual(store.evaluate(universal).judgment, "C")
        store.revise("checker", 3, "scope error", (Audit("remove", "t", "refuted by f and m"),))
        self.assertEqual(store.evaluate(universal).judgment, "R")
        store.revise("checker", 4, "identity error", (Audit("id", "m", "wrong token"),))
        self.assertEqual(store.evaluate(universal).judgment, "U")
