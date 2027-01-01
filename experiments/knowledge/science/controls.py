"""Independent acceptance checks against already validated local registry events."""

from collections import Counter
from fractions import Fraction

from src.scientific import ScientificView

from .. import baseline


def check(condition, name):
    if not condition:
        raise AssertionError(name)


def exercise(view, corrected):
    """Test the consumer with values absent from compiler inputs."""
    seen = []

    def ask(kind, start, end, value, answer=None):
        report = view.ask(kind, start, end, value)
        seen.append([kind, start, end, value, report["status"]])
        if answer is None:
            check(
                report["status"] == "withheld"
                and not {"ratio", "output"} & report.keys(),
                seen[-1],
            )
        else:
            check(
                report["status"] == "accepted"
                and report["output"]["value"] == answer
                and all(p["assertion"]["eligible"] for p in report["evidence"]),
                (seen[-1], report.get("reason")),
            )
        return report

    ask("Length", "cm", "m", "100", "1" if corrected else None)
    ask("Length", "m", "cm", "1", "100" if corrected else None)
    ask("Length", "km", "m", "1", "1000")
    ask("Length", "MicroM", "m", "1000000", "1")
    ask("Length", "m", "MicroM", "1/3", "1000000/3")
    ask("Time", "ms", "s", "1", "1/1000")
    ask("Mass", "g", "kg", "1", "1/1000")
    ask("Mass", "mg", "kg", "1", "1/1000000")
    ask("ElectricCurrent", "mA", "A", "1", "1/1000")
    ask("AmountOfSubstance", "MilliMOL", "MOL", "1", "1/1000")
    ask("LuminousIntensity", "MilliCD", "CD", "1", "1/1000")
    for query in (
        ("Length", "m", "s"),
        ("Time", "kg", "s"),
        ("Distance", "m", "km"),
        ("Length", "m", "missing-unit"),
        ("Length", "m", "MilliM"),
        ("Length", "M2", "M2"),
        ("Time", "SEC", "HR"),
        ("ThermodynamicTemperature", "DEG_C", "K"),
        ("Temperature", "K", "K"),
        ("Length", "M-PER-SEC", "m"),
        ("Length", "m", "urn:synthetic"),
        ("Length", "m", "0000015"),
        ("Length", "M", "M2"),
        ("Power", "DeciB", "W"),
    ):
        ask(*query, "1")
    for raw in ("-1", "1/0", "NaN", "1e309"):
        ask("Length", "km", "m", raw)
    return seen


def delta(store, old, new):
    left, right = [store.load(baseline.verify(store, k)["science"]) for k in (old, new)]

    def group(data):
        return {(r["subject"], r["kind"]): r for r in data["judgments"]}

    a, b = group(left), group(right)
    touched = baseline.impact(store, new, [left["view"], right["view"]])["affected"]
    changed = [k for k in a.keys() | b.keys() if a.get(k) != b.get(k)]
    check(len(changed) == 1, "unexpected mapping churn")
    edits = []
    for pair in changed:
        before, after = a[pair], b[pair]
        check(
            before["id"] in touched and after["id"] in touched,
            "incomplete reverse links",
        )
        check(before["status"] == "conflicting" and after["eligible"], "correction")
        edits.append(dict(pair=pair, old=before["id"], fresh=after["id"]))
    check(left["boundary"]["matrix"] == right["boundary"]["matrix"], "class drift")
    check(
        left["boundary"]["reading"] != right["boundary"]["reading"],
        "missed external change",
    )
    return dict(affected=edits, stable=len(a) - len(edits), closure=len(touched))


def audit(store):
    """Include the entire eligibility matrix in a cheap independent scope check."""
    v = ScientificView(store)
    d = v.data
    counts = Counter(row["role"] for row in d["records"].values())
    grants = d["judgments"]
    accepted = [r for r in grants if r["eligible"]]
    units = {r["subject"] for r in grants}
    check(len(units) == counts["unit"], "unreported units")
    check(
        len(d["boundary"]["roles"]) == 8
        and Counter(d["boundary"]["matrix"].values()) == {"A": 10, "U": 26},
        "role control",
    )
    for grant in accepted:
        u = d["records"][grant["subject"]]
        check(
            grant["status"] == "accepted"
            and not u["flags"]
            and not u["deprecated"]
            and u["offset"] is None
            and grant["kind"] in u["kinds"]
            and u["vector"] == grant["dimension"]
            and u["vector"] == d["records"][grant["kind"]]["vector"]
            and Fraction(u["factor"]) == Fraction(grant["scale"]) > 0,
            grant["id"],
        )
        check(
            not any(x.startswith("urn:") for x in grant["dependencies"]),
            "untrusted evidence",
        )
    for item in d["sources"].values():
        if "statements" in item:
            counts_row = item["coverage"]
            check(
                sum(map(len, store.load(item["statements"]).values()))
                + counts_row["anonymous_deferred"]
                == counts_row["triples"],
                "accounting",
            )
    return dict(
        concepts=len(d["concepts"]),
        acquired=counts,
        coverage=d["coverage"],
        mappings=len(grants),
        status=Counter(x["status"] for x in grants),
        reasons=Counter(x["reason"] for x in grants),
        eligible_by_kind=Counter(x["kind"].split("/")[-1] for x in accepted),
        exact=sum(
            bool(x["factor"]) for x in d["records"].values() if x["role"] == "unit"
        ),
        sources=len(d["sources"]),
        manifest=v.key,
        silver=v.key_data,
    )


def all_pairs(root, destination):
    """Offline cross-product against the persisted scope and lexical multipliers."""
    import json
    import sys

    from ..registry import Registry

    check((root / "history.sqlite").is_file(), "unknown registry")
    view = ScientificView(Registry(root))
    data = view.data
    approved = {(x["subject"], x["kind"]) for x in data["judgments"] if x["eligible"]}
    units = sorted(k for k, v in data["records"].items() if v["role"] == "unit")
    log = []
    seen = set()
    for label, row in sorted(data["authority"]["bases"].items()):
        (kind,) = [
            k
            for k, r in data["records"].items()
            if r["role"] == "kind" and k.endswith("/" + label)
        ]
        reference = row["symbol"]
        for iri in units:
            answer = view.ask(kind, iri, reference, "1")
            value = answer.get("output", {}).get("value")
            if (iri, kind) in approved:
                check(
                    answer["status"] == "accepted"
                    and Fraction(value) == Fraction(data["records"][iri]["factor"]),
                    iri,
                )
                seen.add((iri, kind))
            else:
                check(
                    answer["status"] == "withheld"
                    and not {"output", "ratio"} & answer.keys(),
                    iri,
                )
            log.append([label, iri, reference, answer["status"], value])
    check(seen == approved, "unreachable grant")
    check(
        not any(
            n.startswith(("experiments.e009", "experiments.e010")) for n in sys.modules
        ),
        "fixture import",
    )
    with destination.open("x") as stream:
        json.dump(dict(manifest=view.key, errors=[], pairs=log), stream, sort_keys=True)
    print(len(log), "requests,", len(seen), "licensed")


if __name__ == "__main__":
    from argparse import ArgumentParser
    from pathlib import Path

    parser = ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("destination", type=Path)
    options = parser.parse_args()
    all_pairs(options.root, options.destination)
