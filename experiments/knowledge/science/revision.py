"""Reproduce the historical correction in a dedicated, initially empty local registry."""

import argparse
import json
import resource
from time import perf_counter
from pathlib import Path
import subprocess
import sys

from src.scientific import ScientificView
from .. import baseline
from ..registry import Registry
from .acquire import PINS, LOCK
from .controls import exercise, audit, delta, check
from .__main__ import prepare


def run(root, cache, prior):
    if root.exists() and any(root.iterdir()):
        raise ValueError("select a new isolated registry")
    db = Registry(root)
    times = {}

    def call(op, **kwargs):
        start = perf_counter()
        r = db.execute(kwargs, op)
        times[r["run"]] = dict(
            operation=op.__name__,
            seconds=round(perf_counter() - start, 4),
            peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        )
        return r

    def build(pin):
        info = call(
            prepare,
            release=pin["release"],
            cache=str(cache),
            prior=str(prior),
            online=False,
        )
        event = db.current()
        release = call(
            baseline.build, lock=info["lock"], name=pin["release"], expected=event
        )
        key = release["manifest"]
        proof = call(baseline.validate, key=key, expected=event)
        check(proof["passed"] and not proof["scientific_admission"], "publication gate")
        call(
            baseline.activate,
            action="publish",
            key=key,
            expected=event,
            reason="local version control, no general authorization",
            validation=proof["run"],
        )
        return key

    def switch(key):
        call(
            baseline.activate,
            action="rollback",
            key=key,
            expected=db.current(),
            reason="offline revision check",
        )

    def probe():
        out = subprocess.check_output(
            [
                sys.executable,
                "-B",
                "-m",
                "experiments.knowledge.science",
                "--root",
                str(root),
                "convert",
                "Length",
                "cm",
                "m",
                "100",
            ]
        )
        return json.loads(out)

    jan, july, october = PINS
    first = build(jan)
    old = ScientificView(db)
    original = old.ask("Length", "cm", "m", "100")
    before = audit(db)
    rejected = exercise(old, False)
    second = build(july)
    check(old.ask("Length", "cm", "m", "100")["status"] == "withheld", "stale view")
    approved = ScientificView(db)
    accepted = exercise(approved, True)
    check(
        ScientificView(db, 1).ask("Length", "cm", "m", "100")
        == dict(original, historical=True),
        "history",
    )
    changes = delta(db, first, second)
    switch(first)
    check(
        approved.ask("Length", "cm", "m", "100")["status"] == "withheld",
        "stale approval",
    )
    check(probe()["status"] == "withheld", "reverted authorization")
    switch(second)
    check(probe()["output"]["value"] == "1", "rollback to corrected evidence")
    last = build(october)
    end = ScientificView(db)
    stats = audit(db)
    controls = exercise(end, True)
    check(controls == accepted, "holdout answer drift")
    check(probe() == end.ask("Length", "cm", "m", "100"), "detached evidence mismatch")
    check(
        db.load(first)["silver"] == db.load(last)["silver"]
        and len(db.load(last)["views"]) == 2,
        "core changed",
    )
    check(
        ScientificView(db, 2).ask("Length", "cm", "m", "100")["output"]["value"] == "1",
        "July replay",
    )
    # No writable handles or conversions persist in a release.
    report = dict(
        january=before,
        latest=stats,
        updated=changes,
        timings=times,
        events=db.rows("SELECT * FROM events ORDER BY seq"),
        receipts=db.rows("SELECT * FROM validations ORDER BY expected"),
        queries=[rejected, accepted, controls],
        peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        payload_bytes=sum(p.stat().st_size for p in db.objects.iterdir()),
        active=db.active(),
    )
    (root / "metrics.json").write_text(json.dumps(report, sort_keys=True, indent=2))
    print(
        json.dumps(dict(registry=str(root), active=db.active(), report="metrics.json"))
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "cache", "prior"):
        p.add_argument("--" + name, type=Path, required=True)
    run(**vars(p.parse_args()))
