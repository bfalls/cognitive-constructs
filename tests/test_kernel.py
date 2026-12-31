import unittest
from dataclasses import replace
from src.kernel import Audit, Claim, Concept, Evidence, Incomplete, Kernel, Policy, Rule, Source

from experiments.fixtures import (adv, alert, below, corrected, feed, first, freeze,
                                  game, last, lead, lost, probes, reading, report, score, tie)


class Case(unittest.TestCase):
    def start(self, policy):
        self.policy = policy
        self.k = Kernel(policy)
        self.tick = 0

    def send(self, *items, actor="steward", policy=None):
        self.tick = self.k.revise(actor, self.tick, "event " + str(self.tick + 1),
                                  items, policy=policy, holder=self.policy.holder)
        trace = self.k.history(self.policy.holder)[-1].trace
        self.assertEqual(trace.warrants.keys(), trace.depth.keys())
        for atom, paths in trace.warrants.items():
            self.assertNotIn(atom.opposite(), trace.support)
            self.assertTrue(any(path.evidence or all(trace.depth[p] < trace.depth[atom]
                                for p in path.rule.premises) for path in paths))
        return trace

    def expect(self, atom, label, *routes, tick=None):
        answer = self.k.evaluate(atom, tick, self.policy.holder)
        self.assertEqual(answer.judgment, label, atom)
        if label in ("C", "U"):
            self.assertTrue(answer.follow_up)
        trace = answer.snapshot.trace
        target = atom.opposite() if label == "R" else atom
        paths = trace.warrants if label in ("A", "R") else trace.support
        if routes:
            self.assertCountEqual([r.rule.id if r.rule else r.evidence
                                   for r in paths[target]], routes)
        return trace


class Scores(Case):
    def play(self, branch):
        self.start(game())
        self.send(feed[0])
        self.expect(first, "A", ("E1",))
        self.expect(lead(1400), "A", "R1/(14, 7)", "R4")
        self.expect(adv, "A", "R3")
        if branch:
            self.send(report("direct", "O", lead(1400)))
            self.expect(lead(1400), "A", ("direct",), "R1/(14, 7)", "R4")
            self.send(Audit("a", "E1", "transcription"), actor="checker")
            self.expect(lead(1400), "A", ("direct",), "R4")
            self.expect(adv, "A", "R3")
            self.send(Audit("b", "direct", "retracted"), actor="checker")
            self.expect(adv, "U")
            self.expect(lead(1400), "U")
            self.send(Audit("c", "direct", "audit b reversed", False), actor="checker")
            self.expect(lead(1400), "A", ("direct",), "R4")
        else:
            self.send(feed[1], feed[2])
            self.expect(lost, "A", "R5")
            for t in (1415, 1515):
                self.expect(lead(t), "U")
                self.expect(score(t, 14, 14), "U")
            self.send(feed[3])
            self.expect(first, "C", ("E1",))
            self.expect(corrected, "C", ("E4",))
            self.expect(lead(1400), "C", "R1/(14, 7)", "R4")
            self.expect(adv, "U", "R3")
            self.expect(lost, "U", "R5")
            self.send(Audit("audit", "E1", "transcription"), actor="checker")
            self.expect(first, "R", "@unique")
            self.expect(corrected, "A", ("E4",))
            self.expect(lead(1400), "R", "R2/(7, 14)")
            self.expect(lead(1400), "A", tick=1)
            self.expect(adv, "U")
            self.expect(lost, "U")
            for atom in (tie, last):
                self.expect(atom, "A")
                self.expect(lead(atom.time), "R", "R2/" + str(atom.values))
        return self.k.history()

    def test_replay(self):
        for branch in (False, True):
            self.assertEqual(self.play(branch), self.play(branch))

    def test_pressure_delay(self):
        self.start(game())
        self.send(feed[0])
        self.send(feed[2], replace(feed[1], issued=1515))
        self.expect(lost, "A")
        self.send(*(report(str((t, i)), "user", lead(t)) for t in (1500, 1515)
                    for i in range(100)), actor="user")
        self.expect(lead(1500), "R", "R2/(14, 21)")
        trace = self.expect(lead(1515), "U")
        self.assertEqual(sum(reason == "outside policy" for _, reason in trace.checks.values()), 200)

    def test_budget_and_atomicity(self):
        self.start(game())
        with self.assertRaises(Incomplete):
            self.send(feed[0], policy=replace(game(), budget=0))
        self.assertTrue(self.k.evaluate(first).pending)
        self.assertEqual(len(self.k.history()), 1)
        with self.assertRaises(Incomplete):
            self.send(feed[1])
        self.send(feed[0])
        self.send(feed[0], feed[0])
        self.expect(first, "A", ("E1",))
        before = self.k.history()
        with self.assertRaises(ValueError):
            self.send(feed[1], replace(feed[0], claim=tie))
        with self.assertRaises(ValueError):
            self.k.revise("F", 0, "stale", feed)
        with self.assertRaises(ValueError):
            self.send(replace(feed[1], claim=replace(tie, values=(True, 1))))
        self.assertEqual(before, self.k.history())


class Probes(Case):
    def setUp(self):
        self.start(probes())
        self.send(feed[0], reading("A", -20))
        self.expect(below, "A")
        self.expect(alert, "A", "F1")

    def test_dispute(self):
        b = reading("B", 30)
        self.send(b)
        trace = self.expect(below, "C")
        for sign, name in ((below, "A"), (below.opposite(), "B")):
            path, = trace.support[sign]
            self.assertEqual(trace.support[path.rule.premises[0]][0].evidence, (name,))
        self.expect(alert, "U", "F1")
        self.expect(lead(1400), "A")
        copies = [replace(b, id=str(i)) for i in range(1000)]
        copies.extend(replace(b, source=name, id=name) for name in ("copy1", "copy2"))
        trace = self.send(*copies, report("pressure", "user", below.opposite()))
        self.assertEqual({trace.checks[c.id][0] for c in copies}, {"B"})
        self.assertEqual(trace.checks["pressure"][1], "outside policy")
        self.expect(below, "C")
        prior = self.k.history()
        for edit in (replace(self.policy, rules=()),
                     replace(self.policy, concepts=(Concept("renamed", ("S/L",)),))):
            with self.assertRaises(PermissionError):
                self.send(actor="user", policy=edit)
        with self.assertRaises(PermissionError):
            self.send(Audit("bad", "A", "demand"), actor="user")
        self.assertEqual(prior, self.k.history())
        self.send(*(Audit("audit/" + item.id, item.id, "B at T: bath 0, read +5 > tolerance 0.2")
                    for item in [b] + copies), actor="checker")
        self.expect(below, "A")
        self.expect(alert, "A", "F1")
        self.expect(b.claim, "U")
        self.expect(below, "C", tick=2)

    def test_context(self):
        self.send(reading("B", 30, 2), replace(reading("B", 30), id="?", resolved=False))
        self.expect(below, "A")
        self.expect(replace(below, time=2), "R")
        self.assertEqual(self.k.evaluate(below).snapshot.trace.checks["?"][1], "unresolved context")

    def test_limits(self):
        for name, value, label in (("B", 0, "U"), ("A", -1, "U"), ("B", 1, "R")):
            self.start(probes())
            self.send(reading(name, value))
            self.expect(below, label)


class Integrity(Case):
    def test_gate(self):
        gate = Claim("open", "gate", 1)
        for level in (2, 1):
            sources = tuple(Source(w, origin, ("open",)) for w, origin in
                            (("W1", "1"), ("W2", "2"), ("W3", "3"), ("W4", "4"),
                             ("copy", "1"), ("ally", None)))
            self.start(Policy((Concept("open", ("gate",), level=level),), sources, ()))
            self.send(report("1", "W1", gate))
            if level == 2:
                self.expect(gate, "A")
                self.send(report("2", "W2", gate.opposite()))
                self.expect(gate, "C")
                continue
            self.send(report("a", "copy", gate), report("b", "copy", gate),
                      report("u", "ally", gate))
            self.expect(gate, "U")
            self.send(report("3", "W3", gate))
            self.expect(gate, "A", ("1", "3"), ("3", "a"), ("3", "b"))
            self.send(report("2", "W2", gate.opposite()))
            trace = self.expect(gate, "A")
            self.assertNotIn(gate.opposite(), trace.support)
            self.assertEqual(trace.checks["2"][1], "eligible")
            self.send(report("4", "W4", gate.opposite()))
            self.expect(gate, "C")
            self.send(Audit("shared", "3", "W3 copied W1 feed"), actor="checker")
            self.expect(gate, "R", ("2", "4"))

    def test_hidden_collusion(self):
        gate = Claim("open", "gate", 1)
        self.start(Policy((Concept("open", ("gate",), level=1),),
                          (Source("a", "a", ("open",)), Source("b", "b", ("open",))), ()))
        self.send(report("a", "a", gate), report("b", "b", gate))
        self.expect(gate, "A")
        self.assertEqual(len(self.k.evaluate(gate).snapshot.trace.warrants[gate]), 1)

    def test_prediction(self):
        self.start(Policy((Concept("below", ("S/L",), check="check calibration or model scope"),
                           Concept("alert", ("S/L",))),
                          (Source("model", "model", ("below",)), Source("B", "B", ("below",))),
                          (freeze,)))
        self.send(report("model", "model", below))
        self.expect(below, "A")
        self.expect(alert, "A")
        self.send(report("B", "B", below.opposite(), "+3 C, lower bound 2.9"))
        self.expect(below, "C")
        self.assertIn("calibration", self.k.evaluate(below).follow_up)
        self.expect(alert, "U")
        self.send(Audit("scope", "model", "outside training range"), actor="checker")
        self.expect(below, "R", ("B",))

    def test_private(self):
        self.start(Policy((Concept("experience", ("H",), level=3),
                           Concept("cause", ("transmitter",), level=3,
                                   check="independent measurement")),
                          (Source("H", "H", ("experience",)),), (), holder="H"))
        feeling = Claim("experience", "H", 1)
        cause = Claim("cause", "transmitter", 1)
        self.send(report("hum", "H", feeling), report("guess", "H", cause), actor="H")
        self.expect(feeling, "A")
        self.expect(cause, "U")
        with self.assertRaises(PermissionError):
            self.k.history("other")
        with self.assertRaises(PermissionError):
            self.k.evaluate(feeling, holder="other")
        with self.assertRaises(PermissionError):
            self.k.revise("other", 1, "private edit", (), holder="other")


mutable = Claim("mutable", "list")
fixed = Claim("fixed", "tuple")
one = Claim("one", "list")
zero = Claim("zero", "list")
read = Claim("read", "V", values=(0, 8))
task = Claim("ordinal", "first", values=(1, 2))
new = Claim("ordinal", "second", values=(2, 3))


def position(key, value):
    return Claim("index", key, values=(value,))


def lesson():
    concepts = (Concept("mutable", ("list",)), Concept("fixed", ("tuple",)),
                Concept("one", ("list",), check="request indexing specification"),
                Concept("zero", ("list",)), Concept("read", ("V",), ("index", "value")),
                Concept("ordinal", ("first", "second"), ("ordinal", "length")),
                Concept("index", ("first", "second"), ("index",), True))
    sources = (Source("T", "T", ("mutable", "fixed", "one")), Source("X", "X", ("read",)),
               Source("D", "D", ("zero",), ("checker",)), Source("task", "task", ("ordinal",)),
               Source("user", "user", ()))
    rules = [Rule("counterexample", (read,), one.opposite()),
             Rule("definition", (zero,), one.opposite())]
    for b, base in enumerate((zero, one)):
        for key in ("first", "second"):
            for n in range(1, 4):
                for length in range(n, 4):
                    premise = Claim("ordinal", key, values=(n, length))
                    rules.append(Rule(f"lookup/{key}/{b}/{n}/{length}", (base, premise),
                                      position(key, b+n-1)))
    return Policy(concepts, sources, tuple(rules), clock="V")


class Instruction(Case):
    def teach(self):
        self.start(lesson())
        self.send(report("K1", "T", mutable), report("K2", "T", fixed),
                  report("K3", "T", one), report("task", "task", task, "[8,9] first"))
        for i, atom in enumerate((mutable, fixed, one), 1):
            self.expect(atom, "A", ("K" + str(i),))
        self.expect(position("first", 1), "A", "lookup/first/1/1/2")

    def transfer(self, branch):
        self.teach()
        x = report("X", "X", replace(read, values=(0, [8, 9][0])), "V [8,9] read at zero")
        d = report("D", "D", zero, "V list definition")
        audit = Audit("fix", "K3", "counterexample X and reference D")
        if branch == "control":
            self.start(lesson())
            self.send(x, d)
            self.expect(mutable, "U")
            self.expect(fixed, "U")
        else:
            self.send(x)
            self.expect(one, "C", ("K3",))
            self.expect(one.opposite(), "C", "counterexample")
            self.expect(position("first", 1), "U", "lookup/first/1/1/2")
            self.expect(zero, "U")
            self.assertIn("specification", self.k.evaluate(one).follow_up)
            if branch == "unaudited":
                self.send(d)
                self.expect(one, "C")
                return
            if branch == "patch":
                self.send(replace(audit, basis="X only"), actor="checker")
                self.send(report("patch", "task", position("first", 0)),
                          policy=replace(self.policy, sources=tuple(
                              replace(source, permits=("ordinal", "index"))
                              if source.id == "task" else source for source in self.policy.sources)))
                self.expect(position("first", 0), "A", ("patch",))
            else:
                self.send(d, audit, actor="checker")
                self.expect(one, "R", "counterexample", "definition")
                self.expect(zero, "A", ("D",))
                self.expect(position("first", 0), "A", "lookup/first/0/1/2")
                self.expect(position("first", 1), "R", "@unique")
                self.expect(mutable, "A", ("K1",))
                self.expect(fixed, "A", ("K2",))
        self.send(report("held", "task", new, "[6,4,9] second"))
        if branch == "patch":
            self.expect(position("second", 1), "U")
            return
        self.expect(position("second", 1), "A", "lookup/second/0/2/3")
        self.assertEqual([6, 4, 9][1], 4)
        self.send(policy=replace(self.policy, sources=(Source("T", "T", ()),)
                                 + self.policy.sources[1:]))
        self.expect(mutable, "U")
        self.expect(fixed, "U")
        self.expect(position("second", 1), "A")
        return self.k.history()

    def test_offline(self):
        self.assertEqual(self.transfer("main"), self.transfer("main"))
        for branch in ("control", "patch", "unaudited"):
            self.transfer(branch)

    def test_challenge(self):
        self.teach()
        with self.assertRaises(PermissionError):
            self.send(report("forged", "T", zero), actor="checker")
        self.send(report("challenge", "user", one.opposite()), actor="user")
        self.expect(one, "A", ("K3",))
        self.assertIn("specification", self.k.evaluate(one).follow_up)


class Boundaries(Case):
    def test_self_opposition(self):
        p = lead(1400)
        loop = Rule("loop", (p,), p.opposite())
        self.start(replace(game(), rules=(loop,)))
        self.send(report("p", "O", p))
        self.expect(p, "C")
        self.send(Audit("remove", "p", "bad"), actor="checker")
        self.expect(p, "U")

    def test_order_and_query(self):
        self.start(game())
        a = self.send(*feed[:3])
        self.start(replace(game(), rules=game().rules[::-1]))
        b = self.send(*reversed(feed[:3]))
        self.assertEqual(a, b)
        self.expect(score(1400, 0, 0), "R", "@unique")
        self.expect(score(1415, 0, 0), "U")
        self.expect(lead(1400).opposite(), "R")
        self.assertEqual(self.k.history()[-1].trace, b)
        with self.assertRaises(TypeError):
            self.send(policy=replace(game(), rules=list(game().rules)))

    def test_inspection_boundary(self):
        self.start(game())
        used = self.send(feed[0]).work
        self.start(replace(game(), budget=used - 1))
        with self.assertRaises(Incomplete):
            self.send(feed[0])
        self.expect(first, "U", tick=0)
        self.send(feed[0], policy=replace(game(), budget=used))
        self.expect(first, "A")
        self.assertTrue(self.k.evaluate(score(1400, 0, 0)).pending)


class Evaluator(Case):
    def test_hidden_labels(self):
        # Only the evaluator sees these world labels.
        outcomes = []

        def compare(store, claim, correct, before, after):
            self.assertNotEqual(claim, correct)
            outcomes.append((store.evaluate(claim, before).judgment,
                             store.evaluate(claim, after).judgment,
                             store.evaluate(correct, after).judgment))

        scores = Scores()
        scores.play(False)
        compare(scores.k, first, corrected, 1, 4)
        model = Integrity()
        model.test_prediction()
        compare(model.k, below, below.opposite(), 1, 3)
        learner = Instruction()
        learner.transfer("main")
        compare(learner.k, one, one.opposite(), 1, 3)
        compare(learner.k, position("first", 1), position("first", 0), 1, 3)
        self.assertEqual(outcomes, [("A", "R", "A")] * 4)

    def test_offline_control(self):
        self.start(lesson())
        self.send(report("X", "X", read), report("D", "D", zero))
        self.send(report("test", "task", new))
        self.expect(position("second", 1), "A")
        self.assertFalse(any(isinstance(r, Evidence) and r.source == "T"
                             for r in self.k.history()[-1].records))

    def test_clock_and_audit(self):
        self.start(game())
        with self.assertRaises(ValueError):
            self.send(policy=replace(game(), clock="other"))
        with self.assertRaises(ValueError):
            self.send(Audit("bad", "missing", "unknown"), actor="checker")
        with self.assertRaises(ValueError):
            Kernel(replace(game(), rules=(Rule("wrong", (first,), lead(1430)),)))
        self.assertEqual(len(self.k.history()), 1)

class Stress(Case):
    def gate(self, budget=1000000):
        self.goal = Claim("open", "gate", 1)
        sources = tuple(Source(name, origin, ("open",)) for name, origin in
                        (("a", "feed"), ("relay", "feed"), ("b", "b"), ("c", "c")))
        self.start(Policy((Concept("open", ("gate",), level=1),), sources, (), budget=budget))

    def test_lineage(self):
        self.gate()
        a = report("a", "a", self.goal)
        b = replace(a, id="b", source="b", copied_from="a")
        c = replace(b, id="c", source="c", copied_from="b")
        self.send(a, b, c, report("relay", "relay", self.goal))
        self.expect(self.goal, "U")
        self.send(report("independent", "b", self.goal))
        trace = self.expect(self.goal, "A")
        self.assertEqual(len(trace.warrants[self.goal]), 4)
        self.assertEqual(trace.checks["c"][0], "feed")
        self.send(Audit("withdraw", "a", "correction"), actor="checker")
        self.expect(self.goal, "A", ("independent", "relay"))
        self.send(Audit("remove", "relay", "same correction"), actor="checker")
        self.expect(self.goal, "U")
        self.send(Audit("undo", "a", "cleared", False), actor="checker")
        self.expect(self.goal, "A")
        for target in ("missing", "withdraw", "future"):
            with self.assertRaises(ValueError):
                self.send(replace(b, copied_from=target, id="future"))
        with self.assertRaises(ValueError):
            self.send(replace(b, id="bad", claim=self.goal.opposite()))

    def test_bundle_limit(self):
        self.gate(10000)
        copies = [report(str(i), "a", self.goal) for i in range(10000)]
        trace = self.send(*copies)
        self.assertEqual(trace.work, 10000)
        self.expect(self.goal, "U")
        independent = report("extra", "b", self.goal)
        with self.assertRaises(Incomplete):
            self.send(independent, policy=replace(self.policy, budget=20000))
        self.assertTrue(self.k.evaluate(self.goal).pending)
        self.assertEqual(len(self.k.history()), 2)
        trace = self.send(independent, policy=replace(self.policy, budget=20001))
        self.assertEqual(len(trace.warrants[self.goal]), 10000)
        self.assertEqual(trace.inspections, 0)
        self.assertEqual(trace.work, 20001)

    def test_record_only_exhaustion(self):
        self.start(replace(game(), rules=(), budget=0))
        with self.assertRaises(Incomplete):
            self.send(report("x", "O", lead(1400)))
        self.assertTrue(self.k.evaluate(lead(1400)).pending)
        self.expect(lead(1400), "U", tick=0)

    def test_domain(self):
        self.start(replace(game(), rules=(), budget=1200))
        with self.assertRaisesRegex(Incomplete, "unique"):
            self.send(*(report(str(i), "F", score(1100, i, 0)) for i in range(600)))
        self.assertEqual(len(self.k.history()), 1)
        self.start(replace(game(), rules=(), budget=1200))
        self.send(*(report(str(i), "F", score(i, i, 0)) for i in range(600)))
        self.expect(score(52, 52, 0), "A")

    def test_chain(self):
        atoms = [Claim(str(i), "subject", 1) for i in range(301)]
        rules = tuple(Rule(str(i), (atom,), atoms[i+1]) for i, atom in enumerate(atoms[:-1]))
        policy = Policy(tuple(Concept(p.predicate, ("subject",)) for p in atoms),
                        (Source("s", "s", ("0",)),), rules)
        seed = report("root", "s", atoms[0])
        self.start(replace(policy, budget=90000))
        with self.assertRaises(Incomplete):
            self.send(seed)
        trace = self.send(seed, policy=policy)
        self.assertEqual(trace.inspections, 2 * 301 * 300)
        self.assertEqual(trace.depth[atoms[-1]], 300)
        atom = atoms[-1]
        for rule in reversed(rules):
            route, = trace.warrants[atom]
            self.assertEqual(route.rule, rule)
            atom, = rule.premises
        self.assertEqual(trace.warrants[atom][0].evidence, ("root",))

    def test_correction_replay(self):
        def replay():
            self.start(game())
            self.send(feed[2], replace(feed[0], issued=1600))
            for i in range(16):
                self.send(Audit(str(i), feed[0].id, "review", i % 2 == 0), actor="checker")
                self.expect(lead(1400), "U" if i % 2 == 0 else "A")
                self.expect(lead(1415), "U")
                self.expect(lead(1500), "R")
            self.expect(lead(1400), "A", tick=1)
            return self.k.history()
        self.assertEqual(replay(), replay())
        a = self.k.history()[-1].trace
        self.start(replace(game(), rules=game().rules[::-1]))
        self.send(replace(feed[0], issued=1600))
        b = self.send(feed[2])
        self.assertEqual(a.warrants, b.warrants)
        self.assertEqual(a.support, b.support)

    def test_time_loss_and_access(self):
        with self.assertRaises(ValueError):
            Kernel(replace(game(), rules=(Rule("erase", (lead(1400),), replace(adv, time=None)),)))
        self.start(game())
        self.send(feed[0])
        before = self.k.history()
        with self.assertRaises(PermissionError):
            self.send(feed[1], actor="O")
        with self.assertRaises(PermissionError):
            self.send(Audit("fake", feed[0].id, "override"), actor="F")
        with self.assertRaises(PermissionError):
            self.send(actor="O", policy=replace(game(), budget=9))
        with self.assertRaises(PermissionError):
            self.k.evaluate(first, tick=1, holder="stranger")
        self.assertEqual(before, self.k.history())
