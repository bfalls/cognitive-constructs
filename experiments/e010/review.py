"""Automated evidence decisions and exact, view-local reuse. No registry writes."""

from copy import deepcopy
from fractions import Fraction
import json
import re

from .evidence import HERE, digest, identity

POLICY = "D-008/length/v1"
VERSION = identity(
    {
        name: digest((HERE / name).read_bytes())
        for name in ("review.py", "evidence.py", "readings.json")
    }
)
VALID_PATHS = ["equivalentClass/intersectionOf", "subClassOf"]


def review(facts, kind, vector, reference):
    """Evaluate the scientific claim separately from the historical assertion."""
    if not facts:
        return "unknown", "unit unavailable"
    if facts.get("manifest") and identity(facts["publisher"]) != facts["manifest"]:
        return "incomplete", "broken synthetic manifest"
    if facts.get("path_release") != facts.get("publisher", {}).get("release"):
        return "invalid", "release mismatch"
    if facts.get("offset"):
        return "out of scope", "offset"
    if kind not in facts["kinds"] or not facts["reference"] or not facts["factor"]:
        return "unknown", "missing kind, reference or multiplier"
    if facts["vector"] != vector or facts["reference"] != reference:
        return "conflicting", "dimension or reference mismatch"
    try:
        scale = Fraction(facts["factor"])
    except (ValueError, ZeroDivisionError):
        return "invalid", "malformed multiplier"
    if scale <= 0:
        return "invalid", "nonpositive scale"
    if not facts.get("original", True):
        return "unknown", "missing original"
    if facts.get("location") != reference and not (
        "publisher" in facts or facts.get("fixture")
    ):
        return "unknown", "no scoped definition"
    if "publisher" in facts:
        record = facts["publisher"]
        if record["paths"] != VALID_PATHS or not record["literal"]:
            return "unknown", "missing restriction or definition"
        reading = json.loads((HERE / "readings.json").read_text()).get(
            record["literal"]
        )
        if reading is None:
            return "unknown", "unrecognized statement"
        if Fraction(reading) != Fraction(facts["si"]) or Fraction(facts["si"]) != scale:
            return "conflicting", "publisher definition contradicts SI"
    if not facts.get("norm"):
        return "unknown", "missing definition"
    if scale != Fraction(facts["norm"]):
        return "conflicting", "multiplier disagrees with definition"
    return "accepted", "verified scoped relationship"


def convert(request, ratio):
    """Return normalized values. Original lexical records stay in the query."""

    def number(value):
        if not isinstance(value, str) or not re.fullmatch(
            r"[+-]?(?:\d+(?:\.\d+)?|\d+/\d+)", value
        ):
            raise ValueError("invalid number")
        result = Fraction(value)
        if result < 0:
            raise ValueError("negative length or uncertainty")
        return result

    value = number(request["value"])
    output = {"value": str(value * ratio)}
    if "interval" in request:
        low, high = map(number, request["interval"])
        if low > high:
            raise ValueError("reversed endpoints")
        output["interval"] = [str(low * ratio), str(high * ratio)]
    if "event" in request:
        event = request["event"]
        required = ("id", "bearer", "property", "time", "conditions", "reporter")
        if not all(event.get(k) for k in required) or not (
            event.get("method") or event.get("instrument")
        ):
            raise ValueError("missing context")
        output.update(event=event, uncertainty="unknown")
        if "uncertainty" in request:
            output["uncertainty"] = str(number(request["uncertainty"]) * abs(ratio))
        if "resolution" in request:
            output["resolution"] = str(number(request["resolution"]) * abs(ratio))
    elif "uncertainty" in request or "resolution" in request:
        raise ValueError("missing measurement event")
    return output


class View:
    """Keep old proofs for replay. Validate both dependency IDs before any hit."""

    def __init__(self, evidence):
        self.inputs = deepcopy(evidence)
        self.definitions = {
            key: record
            for key, record in self.inputs.items()
            if isinstance(record, dict) and "factor" in record
        }
        self.context = {k: evidence[k] for k in ("kind", "vector", "reference")}
        self.records = {}
        self.grants = {}
        self.cache = {}
        self.hits = 0
        self.evaluations = 0

    def add_fixture(self, definition):
        """Register one trial-local stipulation in a distinct namespace."""
        name = definition["location"]
        if not name.startswith("urn:e010:fixture:") or name in self.definitions:
            raise ValueError("unscoped or duplicate fixture")
        self.definitions[name] = deepcopy(definition)
        self.stage(name, definition)
        return self.evaluate(name)

    def stage(self, unit, facts, *, intact=True):
        facts = deepcopy(facts)
        if facts:
            facts["ancestry"] = sorted(set(facts["ancestry"]))
        record = dict(
            policy=POLICY,
            evaluator=VERSION,
            context=self.context,
            unit=unit,
            evidence=deepcopy(facts),
            intact=intact,
        )
        key = identity(record)
        self.records[key] = record
        # A fresh stage cannot recover an earlier answer merely by restoring bytes.
        self.cache = {
            k: v
            for k, v in self.cache.items()
            if unit not in (v["request"]["source"], v["request"]["target"])
        }
        self.grants[unit] = dict(
            id=key,
            status="unknown" if intact else "incomplete",
            reason="awaiting evaluation" if intact else "digest mismatch",
        )

    def evaluate(self, unit):
        grant = self.grants[unit]
        record = self.records[grant["id"]]
        if record["intact"]:
            facts = record["evidence"]
            status, reason = review(facts, **self.context)
            if status == "accepted":
                original = self.definitions.get(unit)
                if not original or facts["location"] != original["location"]:
                    status, reason = "invalid", "unbound unit role"
                elif original.get("fixture"):
                    if facts != original:
                        status, reason = "invalid", "fixture scope mismatch"
                elif facts.get("pins") != self.inputs["pins"]:
                    status, reason = "incomplete", "wrong dependency pins"
                elif any(
                    facts[field] != original[field]
                    for field in ("kinds", "vector", "reference", "factor", "ancestry")
                ):
                    status, reason = (
                        "conflicting",
                        "record disagrees with pinned vocabulary",
                    )
                elif facts["location"] != self.context["reference"]:
                    if "publisher" not in facts:
                        status, reason = "unknown", "missing publisher record"
                    elif facts["si"] != self.inputs["si"]:
                        status, reason = "conflicting", "normative evidence changed"
            grant.update(
                status=status, reason=reason, support=len(facts.get("ancestry", []))
            )
            if status == "accepted":
                grant["scope"] = identity([record, "length conversion"])
        return grant["status"]

    def answer(self, request):
        a, b = request["source"], request["target"]
        grants = [
            self.grants.get(u, dict(status="unknown", reason="unknown unit"))
            for u in (a, b)
        ]
        for grant in grants:
            if "id" in grant and identity(self.records[grant["id"]]) != grant["id"]:
                return dict(
                    request=request,
                    status="incomplete",
                    grounds=grants,
                    reason="altered dependency record",
                )
        key = identity([request, grants])
        if key in self.cache:
            self.hits += 1
            return deepcopy(self.cache[key])
        result = dict(request=deepcopy(request), grounds=deepcopy(grants), id=key)

        def refuse(status, reason):
            return dict(result, status=status, reason=reason)

        if not request.get("kind") or a in ("class", "?") or b in ("class", "?"):
            return refuse("invalid", "missing kind or ambiguous designation")
        if (
            request["kind"] != self.context["kind"]
            or request.get("target_kind", request["kind"]) != request["kind"]
            or request.get("claim")
        ):
            return refuse("out of scope", "unsupported kind or claim")
        for grant in grants:
            if grant["status"] != "accepted":
                return refuse(grant["status"], grant["reason"])
        left, right = [
            Fraction(self.records[g["id"]]["evidence"]["factor"]) for g in grants
        ]
        try:
            payload = convert(request, left / right)
        except (ValueError, ZeroDivisionError) as exc:
            return refuse("invalid", str(exc))
        self.evaluations += 1
        result.update(
            status="accepted",
            ratio=str(left / right),
            output=payload,
            reason="both mappings warranted",
        )
        self.cache[key] = deepcopy(result)
        return result


def combine(reports):
    """Compare normalized reports for one measurand in a common target unit."""
    seen = {}
    context = None
    for report in reports:
        if report["status"] != "accepted":
            return report["status"], None
        event = report["output"]["event"]
        current = (
            event["bearer"],
            event["property"],
            event["conditions"],
            event["time"],
            report["request"]["target"],
        )
        if context is not None and current != context:
            return "out of scope", None
        context = current
        value = report["output"]["value"]
        if seen.setdefault(event["id"], value) != value:
            return "conflicting", None
    return "accepted", len(seen)
