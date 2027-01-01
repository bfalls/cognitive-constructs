"""E-010 offline driver and independent answer checks."""

from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import sys

from experiments.e009 import review as baseline
from .evidence import HERE, digest, identity, references, publisher_views
from .review import combine
from .evidence import bind, approved_base

ROOT = Path(".e007/e008-final")
CACHE = Path(".e007/e010")
BASE = Path(".e007/e009/seed-17.json")
EVENT = dict(
    id="obs1",
    bearer="rod",
    property="length",
    time="t1",
    conditions="lab",
    method="ruler",
    reporter="A",
    coverage="unspecified",
    type="standard",
)


def query(value="1", source="cm", target="m", **fields):
    return dict(value=value, source=source, target=target, kind="Length") | fields


def check(condition, label):
    if not condition:
        raise AssertionError(label)


class Trial:
    def __init__(self):
        self.results = {}

    def expect(self, label, view, request, status="accepted", value=None, **fields):
        actual = view.answer(request)
        check(label not in self.results, label)
        self.results[label] = actual
        check(actual["status"] == status, (label, actual))
        if status == "accepted":
            expected = dict(value=value, **fields)
            check(actual["output"] == expected, (label, actual["output"], expected))
        else:
            check("output" not in actual and "ratio" not in actual, label)
        return actual

    def changes(self, ref, records):
        jan, july, october = records
        check(
            july["literal"] == october["literal"] != jan["literal"], "publisher history"
        )
        check(Fraction(ref["si"]) == Fraction(1, 100), "SI control")
        view = approved_base(ref)
        forward = query()
        reverse = query("1", "m", "cm")
        report = query("12.30", event=EVENT, uncertainty="0.05", resolution="0.01")
        probes = [
            (forward, "1/100", {}),
            (reverse, "100", {}),
            (
                report,
                "123/1000",
                dict(event=EVENT, uncertainty="1/2000", resolution="1/10000"),
            ),
        ]
        history = {}
        self.comparisons = {}
        ledger = {}

        def probe(label, obj, status):
            for i, (request, value, meta) in enumerate(probes):
                self.expect(f"{label}/{i}", obj, request, status, value, **meta)

        def change(label, obj, facts, expected, intact=True):
            previous = obj.evaluations
            obj.stage("cm", facts, intact=intact)
            probe(label + "/lookup", obj, "unknown" if intact else "incomplete")
            check(obj.evaluations == previous, label + " premature arithmetic")
            obj.evaluate("cm")
            probe(label + "/review", obj, expected)
            check(
                obj.evaluations - previous
                == (len(probes) if expected == "accepted" else 0),
                label + " fresh arithmetic",
            )
            self.expect(label + "/identity", obj, query(source="m"), value="1")
            ledger.update(obj.records)
            history[label] = deepcopy(obj.grants["cm"])

        def restore(label, obj, facts):
            change(label, obj, facts, "accepted")
            clean = approved_base(ref)
            clean.stage("cm", facts)
            clean.evaluate("cm")
            for request in [p[0] for p in probes] + [query(source="m")]:
                check(clean.answer(request) == obj.answer(request), label + " rebuild")

        first = bind(ref, jan)
        change("January", view, first, "conflicting")
        check(
            Fraction(json.loads((HERE / "readings.json").read_text())[jan["literal"]])
            == 100,
            "January statement",
        )
        good = bind(ref, july)
        change("July", view, good, "accepted")
        hits, evaluations = view.hits, view.evaluations
        probe("July/reuse", view, "accepted")
        check(
            view.hits - hits == len(probes) and view.evaluations == evaluations,
            "cache reuse",
        )
        self.hits = view.hits - hits
        saved = deepcopy(view)
        reversal = deepcopy(good)
        reversal["publisher"]["literal"] = jan["literal"]
        reversal["revision"] = "synthetic-R1"
        reversal["manifest"] = identity(reversal["publisher"])
        change("R1", view, reversal, "conflicting")
        probe("historical July", saved, "accepted")
        check(
            saved.answer(forward) == self.results["July/review/0"], "historical proof"
        )
        restored = dict(
            good, revision="synthetic-R2", manifest=identity(good["publisher"])
        )
        restore("R2", view, restored)
        for label, patch, outcome in [
            ("kind", dict(kinds=["Distance"]), "unknown"),
            ("dimension", dict(vector=ref["time_vector"]), "conflicting"),
            ("reference", dict(reference=None), "unknown"),
            ("review", dict(review_revision=2), "unknown"),
        ]:
            branch = deepcopy(saved)
            edited = dict(good, **patch)
            if label == "review":
                old = branch.grants["cm"]
                branch.stage("cm", edited)
                check(old["id"] != branch.grants["cm"]["id"], "old grant")
                probe("review/lookup", branch, "unknown")
                branch.evaluate("cm")
                ledger.update(branch.records)
                probe("review/fresh", branch, "accepted")
            else:
                change(label, branch, edited, outcome)
            restore(
                label + "/restore", branch, dict(good, revision=label + "-restored")
            )
        raw = (ROOT / "objects" / july["source"]).read_bytes()
        damaged = raw[:-1] + bytes([raw[-1] ^ 1])
        bad = deepcopy(saved)
        change(
            "corrupt", bad, good, "incomplete", intact=digest(damaged) == july["source"]
        )
        restore("recovered", bad, good)
        october_view = deepcopy(saved)
        change("October", october_view, bind(ref, october), "accepted")
        probe("July/replay", saved, "accepted")
        saved.records.update(ledger)
        return saved, good, history

    def controls(self, v, good):
        test = self.expect
        for i, (q, value) in enumerate(
            [
                (query("100"), "1"),
                (query("0"), "0"),
                (query("2", "cm", "cm"), "2"),
                (query("0.1"), "1/1000"),
                (query("1/3", "m", "cm"), "100/3"),
            ]
        ):
            test(f"exact{i}", v, q, value=value)
        test("return", v, query(self.results["exact4"]["output"]["value"]), value="1/3")
        test(
            "interval",
            v,
            query("12.30", interval=["12.25", "12.35"]),
            value="123/1000",
            interval=["49/400", "247/2000"],
        )
        a = test(
            "event",
            v,
            query("12.30", event=EVENT),
            value="123/1000",
            event=EVENT,
            uncertainty="unknown",
        )
        b = test(
            "duplicate",
            v,
            query("0.123", "m", "m", event=EVENT),
            value="123/1000",
            event=EVENT,
            uncertainty="unknown",
        )
        c = test(
            "other value",
            v,
            query("13", event=EVENT),
            value="13/100",
            event=EVENT,
            uncertainty="unknown",
        )
        self.comparisons["duplicate"] = combine([a, b])
        self.comparisons["inconsistent"] = combine([a, c])
        check(
            combine([a, b]) == ("accepted", 1)
            and combine([a, c]) == ("conflicting", None),
            "event reconciliation",
        )
        for field in ("bearer", "conditions"):
            event = dict(EVENT, **{field: "other"})
            d = test(
                "other " + field,
                v,
                query(event=event),
                value="1/100",
                event=event,
                uncertainty="unknown",
            )
            self.comparisons[field] = combine([a, d])
            check(combine([a, d]) == ("out of scope", None), field)
        for field in ("bearer", "time", "conditions", "method"):
            test(
                "missing " + field,
                v,
                query(event={k: t for k, t in EVENT.items() if k != field}),
                "invalid",
            )
        for label, patch in {
            "negative uncertainty": dict(event=EVENT, uncertainty="-1"),
            "interval": dict(interval=["2", "1"]),
            "negative": dict(value="-1"),
            "selection": dict(kind=None),
            "class": dict(source="class"),
            "symbol": dict(target="?"),
            "denominator": dict(value="1/0"),
            "nonfinite": dict(value="NaN"),
        }.items():
            test("invalid " + label, v, query(**patch), "invalid")
        for kind in ("Time", "Mass", "Distance", "Displacement"):
            test(kind, v, query(target_kind=kind), "out of scope")
        for claim in ("exact equality", "improved precision"):
            test(claim, v, query(event=EVENT, claim=claim), "out of scope")
        test("unrecognized", v, query(target="unlisted"), "unknown")
        for i, path in enumerate(good["publisher"]["paths"]):
            pub = dict(good["publisher"], paths=[path])
            v.stage("cm", dict(good, publisher=pub))
            v.evaluate("cm")
            test("one path " + str(i), v, query(), "unknown")
        for label, patch, status in [
            (
                "literal",
                dict(publisher=dict(good["publisher"], literal=None)),
                "unknown",
            ),
            ("withdrawn", {}, "unknown"),
            ("label", dict(factor=None), "unknown"),
            ("mixed", dict(path_release="other-release"), "invalid"),
            ("contrary", dict(factor="9"), "conflicting"),
            ("zero", dict(factor="0"), "invalid"),
            ("negative scale", dict(factor="-1"), "invalid"),
            ("offset", dict(offset=True), "out of scope"),
            ("copies", dict(original=False, ancestry=[]), "unknown"),
        ]:
            v.stage("cm", dict(good, **patch) if patch else {})
            v.evaluate("cm")
            test(label, v, query(), status)
        for label in ("annotation", "derivative"):
            v.stage("cm", dict(good, ancestry=good["ancestry"] * 2, copy=label))
            v.evaluate("cm")
            test(label, v, query(), value="1/100")
            check(v.grants["cm"]["support"] == 1, label)
        v.stage("cm", good)
        v.evaluate("cm")
        fixture = json.loads((HERE / "fixture.json").read_text())
        unit = fixture["location"]
        fixture["fixture"] = True
        v.add_fixture(fixture)
        result = test("novel", v, query("13", unit, "m"), value="7")
        test("novel return", v, query(result["output"]["value"], "m", unit), value="13")
        v.stage(unit, dict(fixture, factor=None))
        v.evaluate(unit)
        test("no scale", v, query("13", unit, "m"), "unknown")
        v.stage("cm", good, intact=False)
        test("interrupted", v, query(), "incomplete")
        v.stage("cm", good)
        v.evaluate("cm")
        test("retry", v, query(), value="1/100")


def run():
    before = {
        k: digest((ROOT / k).read_bytes()) for k in ("history.sqlite", "subset.json")
    }
    ref = references(CACHE / "pins")
    reports = baseline.run(ROOT)
    check(
        baseline.silver.encode(reports) == BASE.read_text().strip(),
        "E-009 reference ledger",
    )
    records = list(publisher_views(ROOT))
    trial = Trial()
    view, good, history = trial.changes(ref, records)
    trial.controls(view, good)
    check(
        before == {k: digest((ROOT / k).read_bytes()) for k in before},
        "registry changed",
    )
    for result in trial.results.values():
        for grant in result["grounds"]:
            if "id" in grant:
                check(grant["id"] in view.records, "missing explanation")
    return dict(
        comparisons=trial.comparisons,
        hits=trial.hits,
        baseline=before,
        classes=digest(BASE.read_bytes()),
        history=history,
        evidence=view.records,
        results=trial.results,
    )


if __name__ == "__main__":
    result = run()
    with Path(sys.argv[1]).open("x") as stream:
        json.dump(result, stream, sort_keys=True, ensure_ascii=False)
    print(len(result["results"]), "queries")
