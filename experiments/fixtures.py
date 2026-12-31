"""Supplied observations and finite rules for E-001 and E-003."""
from dataclasses import replace
from src.kernel import Claim, Concept, Evidence, Policy, Rule, Source


def report(id, source, claim, raw=None):
    return Evidence(id, source, claim, raw or str(claim), claim.time)


def score(t, h, a):
    return Claim("score", "G", t, (h, a))


def lead(t):
    return Claim("lead", "G", t)


first = score(1400, 14, 7)
tie = score(1430, 14, 14)
last = score(1500, 14, 21)
corrected = score(1400, 7, 14)
adv = Claim("advantage", "G", 1400)
lost = Claim("lost", "G", 1430)
feed = tuple(report("E" + str(i), "F", atom)
             for i, atom in enumerate((first, tie, last, corrected), 1))


def game(extra=()):
    concepts = (Concept("score", ("G",), ("home", "away"), True),
                Concept("lead", ("G",)), Concept("advantage", ("G",)),
                Concept("lost", ("G",)))
    rules = []
    for atom in dict.fromkeys((first, tie, last, corrected, *extra)):
        goal = lead(atom.time)
        rules.extend((Rule("R1/" + str(atom.values), (atom,), goal, ">", 0, 1),
                      Rule("R2/" + str(atom.values), (atom,), goal.opposite(), "<=", 0, 1)))
    rules.extend((Rule("R3", (lead(1400),), adv), Rule("R4", (adv,), lead(1400)),
                  Rule("R5", (lead(1400), lead(1430).opposite()), lost, transition=True)))
    return Policy(concepts, (Source("F", "F", ("score",)), Source("O", "O", ("lead",)),
                             Source("user", "user", ())), tuple(rules))


below = Claim("below", "S/L", 1)
alert = Claim("alert", "S/L", 1)
freeze = Rule("F1", (below,), alert)


def reading(source, value, time=1):
    # Exact tenths Celsius, closed interval.
    atom = Claim(source, "S/L", time, (value - 1, value + 1))
    return report(source, source, atom, f"{value}/10 Celsius")


def probes(extra=(), scores=()):
    base = game(scores)
    concepts = [Concept("below", ("S/L",), check="check calibration and model scope"),
                Concept("alert", ("S/L",))]
    rules = [freeze]
    defaults = (reading("A", -20), reading("B", 30), reading("B", 30, 2),
                 reading("B", 0), reading("A", -1), reading("B", 1))
    for p in dict.fromkeys([item.claim for item in defaults] + list(extra)):
        goal = replace(below, time=p.time)
        rules.extend((Rule("M-/" + repr(p), (p,), goal, "<", 1),
                      Rule("M+/" + repr(p), (p,), goal.opposite(), ">=", 0)))
    for instant in sorted({atom.time for atom in extra} - {alert.time}):
        premise = replace(below, time=instant)
        rules.append(Rule(f"F1/{instant}", (premise,), replace(alert, time=instant)))
    for name in ("A", "B"):
        concepts.append(Concept(name, ("S/L",), ("low C/10", "high C/10")))
    sources = tuple(Source(name, origin, (origin,)) for name, origin in
                    (("A", "A"), ("B", "B"), ("copy1", "B"), ("copy2", "B")))
    return Policy(base.concepts + tuple(concepts), base.sources + sources,
                  base.rules + tuple(rules))
