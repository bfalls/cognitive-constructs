"""Local evaluation console. Supply observations, then inspect actual kernel routes."""
import re
import sys
from dataclasses import replace

from experiments.fixtures import adv, alert, below, lead, lost, probes, reading, report, score
from src.kernel import Audit, Evidence, Incomplete, Kernel

HELP = """Scores apply only at the stated time. Probe readings have +/-0.1 C uncertainty.
  probe A -2.0            A or B, Celsius to one decimal, default instant 1
  probe B 3.0 2           optional sample instant (positive integer)
  score 14:00 14 7        time, home points, away points
  observe 14:00 yes       independent witness of a home lead (yes or no)
  withdraw 1 bad sensor   disable report 1, with optional reason
  restore 1               undo a withdrawal in a new revision
  evidence                list report IDs and eligibility
  show                    list judgments and question numbers
  why 1                   explain question 1 at the displayed revision
  why alert 1             ask about an alert at sample instant 1
  why below 1             ask whether the sample was below zero
  why lead 14:15          ask at any time, even without a report
  why score 14:00 7 14    ask about a particular score
  why advantage           ask about the 14:00 advantage
  why lost                ask about losing the lead from 14:00 to 14:30
  history                 list revisions
  back / forward          inspect a previous or later revision
  go 2 / latest           jump to revision 2 or return to live input
  help / quit             show commands or leave this in-memory session
Repeated entries add reports. Withdraw the earlier ID to correct a mistake.
All judgments are provisional. Unknown means the kernel cannot settle the question."""

LABEL = {"incomplete": "incomplete", "A": "accepted", "R": "rejected", "C": "conflicted", "U": "unknown"}


def number(text):
    if not re.fullmatch(r"[0-9]{1,6}", text):
        raise ValueError("enter a whole number from 0 to 999999")
    return int(text)


def clock(text):
    if not re.fullmatch(r"(?:[01]?[0-9]|2[0-3]):[0-5][0-9]", text):
        raise ValueError("use a time like 14:00")
    return int(text.replace(":", ""))


def probe_input(name, value, instant="1"):
    if name.upper() not in ("A", "B") or not re.fullmatch(r"[+-]?[0-9]{1,5}(?:\.[0-9])?", value):
        raise ValueError("use probe A or B and Celsius to at most one decimal")
    tenths = int(value.replace(".", "")) if "." in value else int(value) * 10
    if not number(instant):
        raise ValueError("sample instants start at 1")
    return reading(name.upper(), tenths, int(instant))


def describe(p):
    if p.negative:
        return "opposite of (" + describe(p.opposite()) + ")"
    if p.predicate in ("A", "B"):
        low, high = p.values
        return f"probe {p.predicate} at T{p.time}: {(low+1)/10:.1f} C [{low/10:.1f}, {high/10:.1f}]"
    if p.predicate in ("alert", "below"):
        title = "freeze alert" if p.predicate == "alert" else "temperature below zero"
        return f"{title} at T{p.time}"
    when = f"{p.time // 100:02}:{p.time % 100:02}"
    if p.predicate == "score":
        return f"score {p.values[0]} to {p.values[1]} at {when}"
    if p.predicate == "lead":
        return "home team leads at " + when
    return "advantage at 14:00" if p == adv else "lead lost between 14:00 and 14:30"


def rule_text(rule):
    key = rule.id.split("/")[0]
    if key in ("R1", "R2"):
        h, a = rule.premises[0].values
        return f"{key}: {h} {rule.comparison} {a}"
    if key in ("M-", "M+"):
        bound = rule.premises[0].values[rule.left] / 10
        role = "upper" if rule.left else "lower"
        return f"{key}: {role} bound {bound:.1f} {rule.comparison} 0 C"
    return {
        "@unique": "Only one score can hold at the same time",
        "R3": "R3: a lead gives an advantage",
        "R4": "R4: an advantage implies a lead",
        "R5": "R5: requires a lead at 14:00 and explicit nonlead at 14:30",
        "F1": "F1: an alert requires below-zero evidence",
    }[key]


def explain(answer):
    if answer.pending:
        print(f"{describe(answer.query)}: incomplete. {answer.follow_up}.")
        return
    trace = answer.snapshot.trace

    def visit(atom, indent, ancestors):
        if atom in ancestors:
            print(indent + "Cycle revisits " + describe(atom) + ". No independent evidence here.")
            return
        if atom in trace.warrants:
            state = "warranted"
        elif atom.opposite() in trace.support:
            state = "disputed"
        else:
            state = "blocked by a disputed dependency"
        print(indent + describe(atom) + " — " + state)
        for path in trace.support[atom]:
            if path.evidence:
                print(indent + "  Eligible report " + ", ".join(path.evidence))
            else:
                print(indent + "  " + rule_text(path.rule))
                for premise in path.rule.premises:
                    visit(premise, indent + "    ", ancestors | {atom})

    query = answer.query
    print(f"Revision {answer.snapshot.tick}. {describe(query)}: {LABEL[answer.judgment]}")
    for sign, title in ((query, "For"), (query.opposite(), "Against")):
        if sign in trace.support:
            print(title)
            visit(sign, "  ", set())
    if answer.judgment == "U" and query not in trace.support and query.opposite() not in trace.support:
        if query.predicate == "alert":
            print("F1 needs a supported below-zero premise at this instant.")
        elif query.predicate == "below":
            print("No eligible range lies entirely below zero or entirely at or above zero.")
        elif query == lost:
            print("R5 needs a lead at 14:00 and explicit nonlead at 14:30.")
        elif query == adv or query == lead(1400):
            print("No grounded support. The lead and advantage cycle cannot support itself.")
        else:
            print("No eligible support at this time. Earlier scores do not persist.")
    if query.predicate in ("below", "alert"):
        for item in answer.snapshot.records:
            if isinstance(item, Evidence) and item.claim.subject == query.subject and item.claim.time == query.time:
                low, high = item.claim.values
                status = trace.checks[item.id][1]
                if status != "eligible":
                    print(f"Report {item.id} excluded: {status}.")
                elif low < 0 <= high:
                    print(f"Report {item.id}: {describe(item.claim)} spans zero. It cannot settle which side of zero applies.")
        if query.predicate == "alert" and answer.judgment == "U":
            premise = replace(below, time=query.time)
            if premise in trace.support and premise.opposite() in trace.support:
                print("The probes disagree. The kernel suspends the alert without denying it.")
            elif premise.opposite() in trace.warrants:
                print("A nonnegative temperature fails F1. No rule explicitly denies an alert.")
            print(f"Use why below {query.time} to inspect the temperature evidence.")
    for item in answer.snapshot.records:
        if (isinstance(item, Evidence) and item.claim.subject == "G"
                and item.claim.time == query.time and trace.checks[item.id][1] != "eligible"):
            print(f"Report {item.id} excluded: {trace.checks[item.id][1]}.")
    if answer.judgment == "C":
        print("Both sides have support. The kernel suspends judgment.")
    if answer.follow_up:
        print("Suggested check: " + answer.follow_up)


def question(words):
    match words:
        case ["lead", time]:
            return lead(clock(time))
        case ["score", time, home, away]:
            return score(clock(time), number(home), number(away))
        case ["below" | "alert" as name, instant] if number(instant):
            return replace(below if name == "below" else alert, time=int(instant))
        case ["lost"]:
            return lost
        case ["advantage"]:
            return adv
        case _:
            raise ValueError("use why NUMBER or a question from help")


class Session:
    def __init__(self):
        self.kernel = Kernel(probes())
        self.tick = self.latest = 0

    def snapshot(self):
        return self.kernel.history()[self.tick]

    def questions(self):
        claims = {}
        for item in self.snapshot().records:
            if isinstance(item, Audit):
                continue
            p = item.claim
            goals = [p]
            if p.subject == "S/L":
                goals.extend((replace(below, time=p.time), replace(alert, time=p.time)))
            else:
                goals = [replace(p, negative=False), lead(p.time)]
                if p.time == 1400:
                    goals.append(adv)
                if p.time in (1400, 1430):
                    goals.append(lost)
            for goal in goals:
                claims[goal] = None
        return list(claims)

    def evaluate(self, claim):
        # Only an explicitly earlier view may bypass pending revision work.
        return self.kernel.evaluate(claim, None if self.tick == self.latest else self.tick)

    def show(self, previous=None):
        snap = self.snapshot()
        print(f"Revision {self.tick} of {self.latest}. {snap.reason}")
        if self.tick != self.latest:
            print("Historical view. Type latest before entering new evidence.")
        queries = self.questions()
        if not queries:
            print("Empty. Try probe A -2.0 or score 14:00 14 7")
        for i, p in enumerate(queries, 1):
            label = LABEL[self.evaluate(p).judgment]
            if previous is not None and label != "incomplete":
                old = LABEL[self.kernel.evaluate(p, previous).judgment]
                if old != label:
                    label = old + " -> " + label
            print(f"  {i}. {describe(p)}: {label}")
        if queries:
            print("Use why NUMBER to explain a question. Use evidence to find report IDs.")

    def add(self, item, reason):
        old = self.snapshot()
        scores, ranges = [], []
        for record in (*old.records, item):
            if isinstance(record, Evidence):
                if record.claim.predicate == "score":
                    scores.append(record.claim)
                elif record.claim.subject == "S/L":
                    ranges.append(record.claim)
        # Supply the fixture comparisons for newly entered values at this tick.
        policy = replace(probes(ranges, scores), budget=old.policy.budget)
        actor = "checker" if isinstance(item, Audit) else "steward"
        self.latest = self.kernel.revise(actor, self.latest, reason, (item,),
                                         policy=policy if policy != old.policy else None)
        self.tick = self.latest
        self.show(old.tick)

    def execute(self, line):
        words = line.lower().split()
        if not words or words[0].startswith("#"):
            return
        match words:
            case ["help"]:
                print(HELP)
            case ["show"]:
                self.show()
            case ["history"]:
                for r in self.kernel.history():
                    print(">" if r.tick == self.tick else " ", r.tick, r.reason)
            case ["back"] | ["forward"] | ["latest"] | ["go", _]:
                if words[0] == "go":
                    target = number(words[1])
                elif words[0] == "latest":
                    target = self.latest
                else:
                    target = self.tick + (1 if words[0] == "forward" else -1)
                if not 0 <= target <= self.latest:
                    raise ValueError(f"choose a revision from 0 to {self.latest}")
                previous = self.tick
                self.tick = target
                self.show(previous)
            case ["evidence"]:
                snap = self.snapshot()
                for item in snap.records:
                    if isinstance(item, Evidence):
                        print(f"Report {item.id}, source {item.source}: {describe(item.claim)}"
                              f" — {snap.trace.checks[item.id][1]}")
                    else:
                        print(f"Audit {item.id} on report {item.target}: {item.basis}")
            case ["why", *args]:
                if len(args) == 1 and args[0].isdigit():
                    n = number(args[0])
                    queries = self.questions()
                    if not 1 <= n <= len(queries):
                        raise ValueError("choose a question number from show")
                    query = queries[n-1]
                else:
                    query = question(args)
                explain(self.evaluate(query))
            case _:
                if self.tick != self.latest:
                    raise ValueError("historical view is read-only. Type latest to resume")
                self.edit(words, line)

    def edit(self, words, line):
        record_id = str(self.tick + 1)
        match words:
            case ["probe", name, value, *time] if len(time) <= 1:
                item = replace(probe_input(name, value, *time), id=record_id)
            case ["score", time, home, away]:
                item = report(record_id, "F", score(clock(time), number(home), number(away)))
            case ["observe", time, "yes" | "no" as reply]:
                goal = lead(clock(time))
                item = report(record_id, "O", goal if reply == "yes" else goal.opposite())
            case ["withdraw" | "restore" as action, target, *details]:
                snap = self.snapshot()
                if target not in snap.trace.checks:
                    raise ValueError("choose a report ID from evidence")
                disable = action == "withdraw"
                if disable == (snap.trace.checks[target][1] == "invalidated"):
                    raise ValueError("report already in that state")
                basis = " ".join(details) or action
                self.add(Audit(record_id, target, basis, disable), line)
                return
            case _:
                raise ValueError("type help for command formats")
        self.add(item, f"Report {record_id}: {describe(item.claim)}")


def main():
    session = Session()
    print("Evaluation only. Empty session. Enter your own evidence.")
    print("Try probe A -2.0 or score 14:00 14 7. Type help for commands.")
    print("Readings use +/-0.1 C. A new entry adds evidence. Type evidence to see report IDs.")
    while True:
        try:
            line = input("kernel> " if sys.stdin.isatty() else "").strip()
            if line.lower() in ("quit", "exit"):
                break
            if not sys.stdin.isatty() and line:
                print("> " + line)
            session.execute(line)
        except (EOFError, KeyboardInterrupt):
            break
        except (ValueError, Incomplete) as error:
            print("Cannot apply:", error)


if __name__ == "__main__":
    main()
