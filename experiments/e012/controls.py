"""Offline oracle and synthetic cases. Test-only, with no publication privileges."""

import argparse
import json
from collections import Counter
from dataclasses import asdict, replace
from pathlib import Path

from src.metrology import (
    DifferenceModel,
    Interval,
    Precision,
    Provenance,
    QuantityValue,
    Review,
    Uncertainty,
)
from src.scientific import ScientificView

from ..knowledge.metrology.catalog import open_catalog, verify
from ..knowledge.metrology.service import connect, decode, dispatch
from ..knowledge.registry import Registry

HERE = Path(__file__).parent


def load(name):
    return json.loads((HERE / name).read_text())


def run(registry, definitions, receipt, history_proof):
    answers = {}
    checks = Counter()

    def expect(group, case, condition):
        checks[group] += 1
        if not condition:
            raise AssertionError(group + ": " + case)

    def record(group, name, answer, expected, **checks):
        if name in answers:
            raise ValueError("duplicate fixture name")
        answers[name] = answer
        expect(group, name, answer["status"] == expected)
        if expected not in ("accepted", "supported"):
            expect(
                "numeric refusals",
                name,
                not ({"output", "ratio", "arithmetic", "scale"} & answer.keys()),
            )
        for k, v in checks.items():
            expect(group, name + "/" + k, answer.get(k) == v)
        return answer

    oracle = load("expectations.json")
    inputs = load("reports.json")
    a, b = map(decode, inputs)
    reader = ScientificView(registry)
    key, doc = open_catalog(definitions, reader, receipt)
    verify(definitions, reader, key, replay=True)
    live = connect(definitions, registry, receipt)
    from src.metrology import Measurements

    try:
        Measurements(reader, dict(doc, rules={}), key)
    except ValueError:
        checks["integrity"] += 1
    else:
        raise AssertionError("tampered grant accepted")
    expect(
        "source",
        "profile",
        all(
            t["artifact"] and t["clause"] and t["page"] and t["interpretation"]
            for t in doc["claims"].values()
        ),
    )
    for name, grant in doc["rules"].items():
        expect(
            "source",
            name,
            grant["status"] == "licensed"
            and all(
                grant["identity"] in doc["dependencies"][ground]
                for ground in grant["dependencies"]
            ),
        )
    expect(
        "source",
        "only reviewed scope",
        set(doc["rules"]) == {"scale", "comparison", "evidence", "difference"},
    )
    expect(
        "source",
        "no report",
        not any(k in doc for k in ("observations", "reports", "audits")),
    )
    expect(
        "source",
        "refuse nonlinear",
        "nonlinear-models" in doc["rules"]["difference"]["uses"]
        and "relativeStandardUncertainty" in doc["deferred"],
    )

    def scale(name, row, target="m", status="accepted"):
        result = record("conversion", name, live.scale(row, target), status)
        if status == "accepted":
            expect(
                "proof",
                name,
                result["evidence"] == "unevaluated"
                and result["grounds"]["report"] == asdict(row)
                and len(result["grounds"]["dependency"]["mappings"]) == 2,
            )
            return result["arithmetic"]

    first = scale("rod", a)
    standard = oracle["length"]
    expect(
        "exact",
        "rod",
        first["value"] == standard["value"]
        and first["uncertainty"]["width"] == standard["standard"]
        and first["resolution"] == standard["resolution"]
        and [first["interval"][k] for k in ("low", "high")] == standard["interval"],
    )
    expect(
        "epistemic",
        "original",
        a.reading.value == "12.30" and a.accuracy is None and a.precision is None,
    )
    other = scale("alternative unit", b)
    expect(
        "exact",
        "decimal prefixes",
        first["value"] == other["value"]
        and other["resolution"] == "1/2000"
        and other["uncertainty"]["width"] == "1/4000",
    )
    expanded = replace(
        a, uncertainty=Uncertainty("expanded", "0.10", "2", "0.95", "stated model")
    )
    w = scale("expanded", expanded)["uncertainty"]
    expect(
        "exact",
        "expanded",
        w["width"] == standard["expanded"]
        and w["factor"] == "2"
        and w["coverage"] == "0.95",
    )
    r = scale(
        "expanded no probability",
        replace(a, uncertainty=Uncertainty("expanded", "0.10")),
    )
    expect(
        "epistemic",
        "factor absent",
        r["uncertainty"]["factor"] is None and r["uncertainty"]["coverage"] is None,
    )
    r = scale("unknown u", replace(a, uncertainty=None, resolution=None, interval=None))
    expect(
        "epistemic",
        "no zero default",
        r["uncertainty"] == "unknown" and "resolution" not in r and "interval" not in r,
    )
    precise = replace(
        a,
        precision=Precision("0.02", "same conditions", 8, "replicate register"),
        accuracy="source says close",
        reference=QuantityValue("12.31", "cm"),
    )
    r = scale("separate statistics", precise)
    expect(
        "exact",
        "precision",
        r["reported_precision"]["dispersion"] == "1/5000"
        and r["reported_difference_from_reference"] == "-1/10000"
        and "accuracy" not in r,
    )
    expect(
        "epistemic",
        "no false claims",
        not any(
            k in first
            for k in (
                "precision",
                "accuracy",
                "error",
                "coverage",
                "confidence",
                "significant_digits",
            )
        ),
    )
    signed = replace(
        a,
        property=replace(
            a.property,
            kind="ElectricCurrent",
            property="directed-current",
            orientation="positive terminal A to B",
        ),
        reading=QuantityValue("-250", "mA"),
        resolution="1",
        uncertainty=Uncertainty("standard", "10"),
        interval=Interval("guaranteed", "-300", "-200", "declared bounds"),
    )
    res = scale("signed", signed, "A")
    expect(
        "exact",
        "signed",
        res["value"] == oracle["signed"]["value"]
        and res["uncertainty"]["width"] == "1/100"
        and res["resolution"] == "1/1000"
        and [res["interval"][f] for f in ("low", "high")]
        == oracle["signed"]["interval"],
    )
    scale(
        "unsigned orientation",
        replace(signed, property=replace(signed.property, orientation=None)),
        "A",
        "unknown",
    )
    for name, changes in {
        "negative uncertainty": dict(uncertainty=Uncertainty("standard", "-1")),
        "negative extent": dict(reading=QuantityValue("-1", "cm")),
        "reversed interval": dict(interval=Interval("guaranteed", "5", "4", "hard")),
        "nonfinite": dict(reading=QuantityValue("inf", "cm")),
        "bad denominator": dict(reading=QuantityValue("2/0", "cm")),
        "bad factor": dict(uncertainty=Uncertainty("expanded", "1", "0")),
        "negative resolution": dict(resolution="-1"),
        "precision without repeats": dict(
            precision=Precision("1", "repeat", 1, "stated")
        ),
        "future event": dict(event=replace(a.event, time=42)),
        "mixed uncertainty": dict(uncertainty=Uncertainty("standard", "1", "2")),
        "factor on tolerance": dict(
            interval=Interval("tolerance", "0", "1", "specification", "0.9")
        ),
    }.items():
        scale(
            name,
            replace(a, **changes),
            status="unknown" if name == "precision without repeats" else "invalid",
        )
    scale("cross dimension", a, "s", "unknown")
    scale("unlicensed scale", a, "mm", "unknown")
    scale(
        "unreported conditions",
        replace(a, property=replace(a.property, conditions=())),
        status="unknown",
    )
    scale(
        "absent method and device",
        replace(a, event=replace(a.event, instrument=None, method=None)),
        status="unknown",
    )
    scale(
        "unsupported uncertainty",
        replace(a, uncertainty=Uncertainty("relative", "0.1")),
        status="out of scope",
    )
    scale("numeric accuracy", replace(a, accuracy="99%"), status="out of scope")

    def proof(name, ledger, keys=("a",), expectation="supported", unit="m", **kw):
        result = record(
            "evidence", name, ledger.evaluate(keys, unit, **kw), expectation
        )
        if expectation in ("accepted", "supported"):
            expect(
                "proof",
                name,
                all(
                    item["content"] and item["checks"]
                    for item in result["grounds"]["proofs"]
                ),
            )
        return result

    def pair(name, left, right, status="undetermined", support=None, target="cm"):
        r = proof(
            name, Review(live, [left, right]), (left.id, right.id), status, target
        )
        if support is not None:
            expect("lineage", name, r["support"] == support)
        return r

    B = b.event
    independent = pair("two sources", a, b, support="independent")
    expect(
        "epistemic",
        "equal estimate only",
        independent["estimate_order"] == "same numeral" and "output" not in independent,
    )
    clone = replace(a, id="copy", provenance=Provenance("feed", "other", (), 14, "a"))
    pair("copied statement", a, clone, support="dependent")
    pair("same id", a, a, support="dependent")
    pair(
        "same origin",
        a,
        replace(b, provenance=replace(b.provenance, origin=a.provenance.origin)),
        support="dependent",
    )
    pair(
        "shared standard",
        a,
        replace(
            b,
            calibration=replace(b.calibration, traceability=a.calibration.traceability),
        ),
        support="dependent",
    )
    pair(
        "shared ancestry",
        a,
        replace(
            b, provenance=replace(b.provenance, dependencies=(a.provenance.origin,))
        ),
        support="dependent",
    )
    pair(
        "duplicate event",
        a,
        replace(a, id="repeat", provenance=b.provenance),
        support="dependent",
    )
    pair(
        "same event disagreement",
        a,
        replace(a, id="change", reading=QuantityValue("12.31", "cm")),
        "conflict",
        "dependent",
    )
    for name, patch in {
        "other bearer": dict(property=replace(b.property, bearer="different")),
        "other conditions": dict(
            property=replace(b.property, conditions=(("temperature", "cold"),))
        ),
        "other property": dict(property=replace(b.property, property="radius")),
        "other instant": dict(event=replace(B, time=11)),
        "other protocol": dict(event=replace(B, procedure="different")),
    }.items():
        pair(name, a, replace(b, **patch), "incompatible")
    for name, patch in {
        "unattributed": dict(provenance=replace(b.provenance, origin=None)),
        "undeclared lineage": dict(provenance=replace(b.provenance, dependencies=None)),
        "missing calibration": dict(calibration=None),
        "failed calibration": dict(calibration=replace(b.calibration, passed=False)),
        "expired certificate": dict(calibration=replace(b.calibration, end=10)),
        "missing linkage": dict(calibration=replace(b.calibration, traceability=())),
        "unknown method": dict(event=replace(B, method=None)),
        "absent time": dict(event=replace(B, time=None)),
    }.items():
        proof(name, Review(live, [replace(b, **patch)]), ("b",), "unknown")
    proof("interrupted", Review(live, [a], budget=0), expectation="incomplete")
    proof("support without uncertainty", Review(live, [replace(a, uncertainty=None)]))
    observation = replace(b, reading=QuantityValue("13", "cm"))
    for role, status in (
        ("guaranteed", "conflict"),
        ("statistical", "undetermined"),
        ("tolerance", "requirement"),
    ):

        def span(low, high):
            return Interval(
                role,
                low,
                high,
                "given basis",
                "0.95" if role == "statistical" else None,
            )

        left = replace(a, interval=span("12", "13"))
        for close, limits in ((True, ("12", "15")), (False, ("14", "15"))):
            right = replace(observation, interval=span(*limits))
            result = pair(
                role + str(close),
                left,
                right,
                "undetermined" if close and role == "guaranteed" else status,
            )
            if role == "guaranteed" and close:
                expect(
                    "intervals",
                    "bounded set",
                    result["intersection"] == oracle["enclosures"]["intersect"]
                    and result["difference"] == oracle["enclosures"]["difference"],
                )
            else:
                expect(
                    "intervals",
                    "no unauthorized enclosure",
                    not {"intersection", "difference"} & result.keys(),
                )

    terms = (a.id, b.id)
    model = DifferenceModel(
        terms,
        "cm",
        "0",
        Review.scope(a),
        "model card: bounded control",
        True,
        ("1", "-1"),
        (
            "linear response",
            "covariance in target squared",
            "both inputs accounted for",
        ),
    )
    x = replace(
        a,
        reading=QuantityValue("15", "cm"),
        uncertainty=Uncertainty("standard", "3"),
        interval=None,
    )
    y = replace(
        b,
        reading=QuantityValue("120000", "MicroM"),
        uncertainty=Uncertainty("standard", "40000"),
    )
    series = Review(live, [x, y])
    for cov, expected in oracle["variance"].items():
        row = proof(
            "cov " + cov,
            series,
            terms,
            "accepted",
            "cm",
            model=replace(model, covariance=cov),
        )
        z = row["output"]
        expect(
            "exact",
            "GUM " + cov,
            z["value"] == "3"
            and z["variance"] == expected
            and z["standard"]
            == {
                "25": "5",
                "13": {"sqrt": "13"},
                "37": {"sqrt": "37"},
                "1": "1",
                "49": "7",
            }[expected],
        )
    for n, patch, status in [
        ("absent covariance", dict(covariance=None), "unknown"),
        ("budget", dict(complete=False), "unknown"),
        ("no model", dict(basis=""), "unknown"),
        ("no assumptions", dict(assumptions=()), "unknown"),
        ("wrong orientation", dict(sensitivities=("1", "1")), "out of scope"),
        ("non physical covariance", dict(covariance="13"), "invalid"),
        ("unbound budget", dict(scope="other"), "incompatible"),
        ("wrong unit", dict(target="m"), "invalid"),
    ]:
        proof(n, series, terms, status, "cm", model=replace(model, **patch))
    for k, u in (
        ("missing standard", None),
        ("unsupported expanded", Uncertainty("expanded", "8", "2")),
    ):
        proof(
            k,
            Review(live, [x, replace(y, uncertainty=u)]),
            terms,
            "unknown",
            "cm",
            model=model,
        )
    shared = replace(
        y, provenance=replace(y.provenance, dependencies=x.provenance.dependencies)
    )
    proof(
        "zero inferred from lineage",
        Review(live, [x, shared]),
        terms,
        "unknown",
        "cm",
        model=model,
    )

    session = Review(live, [a, clone, b])
    proof("prior", session)
    for target in ("certificate:A", "report:a"):
        revision = session.tick
        session.audit("checker", revision, "control failed", target)
        proof("suspended " + target, session, expectation="unknown")
        proof("copy suspended " + target, session, ("copy",), "unknown")
        proof("unaffected " + target, session, ("b",))
        proof("historical " + target, session, tick=revision)
        session.audit(
            "checker", session.tick, "independent check restored", target, False
        )
        proof("restored " + target, session)
    proof("copy restored", session, ("copy",))
    try:
        session.audit("reader", session.tick, "unauthorized", "report:a")
    except PermissionError:
        checks["authorization"] += 1
    else:
        raise AssertionError("unauthorized audit")
    try:
        Review(live, [a, replace(a, reading=QuantityValue("1", "cm"))])
    except ValueError:
        checks["identity"] += 1
    else:
        raise AssertionError("silently replaced testimony")

    jan = connect(definitions, registry, history_proof, 1)
    scale_jan = Review(jan, [a, b])
    proof("historical correction", scale_jan, expectation="unknown")
    proof("independent prefix", scale_jan, ("b",))
    proof("new mapping", Review(live, [a]))
    try:
        connect(definitions, registry, receipt, 1)
    except ValueError:
        checks["scope"] += 1
    else:
        raise AssertionError("copied scientific grant")
    expect(
        "fresh",
        "same reporting context",
        dispatch(live, dict(query=["a"], reports=inputs, unit="m"))["output"]["value"]
        == standard["value"],
    )
    return dict(
        results=answers,
        counts=dict(checks),
        silver=key,
        definition_count=len(doc["claims"]),
        relationships=len(doc["links"]),
        grants=sorted(doc["rules"]),
        cases=len(answers),
        events=len({r.event.id for r in (a, b, clone)}),
        observations="private synthetic controls only",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "base", "receipt", "history", "out"):
        parser.add_argument(name)
    ns = parser.parse_args()
    result = run(
        Registry(Path(ns.base)), Registry(Path(ns.root)), ns.receipt, ns.history
    )
    with Path(ns.out).open("x") as output:
        json.dump(result, output, sort_keys=True, ensure_ascii=False)
    print(result["cases"], result["counts"])
