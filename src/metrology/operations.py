"""Scoped measurement operations. The unit and grant providers are injected by the reader."""

import json
from dataclasses import asdict
from fractions import Fraction
from hashlib import sha256
from math import isqrt
from typing import Protocol

from ..quantities import convert
from .model import DifferenceModel, Observation


class Scales(Protocol):
    key: str
    selected: dict
    key_data: str
    historical: bool

    def guard(self): ...
    def ask(self, kind, start, end, value): ...


class Gap(ValueError):
    """No numerical license. Keep a precise disposition and its grounds."""

    def __init__(self, status, reason, proof=None):
        super().__init__(reason)
        self.status = status
        self.proof = proof


def require(test, reason, status="invalid"):
    if not test:
        raise Gap(status, reason)


def exact(value, *, signed=False):
    """Use the E-010 lexical gate on magnitudes; sign permission comes from the domain."""
    require(isinstance(value, str) and len(value) <= 256, "bad number")
    negative = value.startswith("-")
    if negative:
        require(signed, "negative magnitude outside domain")
        value = value[1:]
        require(not value.startswith(("+", "-")), "invalid sign")
    try:
        magnitude = Fraction(convert({"value": value}, Fraction(1))["value"])
    except (ZeroDivisionError, ValueError) as exc:
        raise Gap("invalid", "malformed exact input") from exc
    return -magnitude if negative else magnitude


def normalize(report, grant, scope, roles):
    """Transform a datum and reported widths without manufacturing a new event."""
    ratio = Fraction(grant["ratio"])
    require(ratio > 0, "positive scale required")
    signed = scope == "signed-direction" and bool(report.property.orientation)

    def point(raw):
        return str(exact(raw, signed=signed) * ratio)

    def width(raw):
        return str(exact(raw) * abs(ratio))

    output = dict(
        value=point(report.reading.value),
        unit=grant["target"],
        kind=grant["kind"],
        uncertainty="unknown",
    )
    if report.resolution is not None:
        require(exact(report.resolution) > 0, "nonpositive resolution")
        output["resolution"] = width(report.resolution)
    if report.precision is not None:
        precision = report.precision
        require(
            precision.conditions
            and precision.record
            and type(precision.repeats) is int
            and precision.repeats > 1,
            "missing repetition study",
            "unknown",
        )
        output["reported_precision"] = dict(
            asdict(precision),
            dispersion=width(precision.dispersion),
            statistic="stated replicate standard deviation",
        )
    if report.accuracy is not None:
        require(
            type(report.accuracy) is str
            and report.accuracy.strip()
            and not any(z.isdigit() for z in report.accuracy),
            "accuracy is qualitative",
            "out of scope",
        )
    if report.uncertainty is not None:
        u = report.uncertainty
        require(
            u.mode in ("standard", "expanded"),
            "unsupported uncertainty",
            "out of scope",
        )
        if u.mode == "standard":
            require(
                u.factor is None and u.coverage is None,
                "misclassified standard uncertainty",
            )
        if u.factor is not None:
            require(exact(u.factor) > 1, "invalid coverage factor")
        if u.coverage is not None:
            require(u.basis and 0 < exact(u.coverage) < 1, "unsupported coverage")
        output["uncertainty"] = dict(asdict(u), width=width(u.width))
    if report.interval is not None:
        span = report.interval
        require(
            span.role in roles and span.basis, "missing interval semantics", "unknown"
        )
        low, high = point(span.low), point(span.high)
        require(Fraction(low) <= Fraction(high), "reversed endpoints")
        if span.role == "statistical":
            require(span.coverage is not None, "unspecified coverage", "unknown")
            require(0 < exact(span.coverage) < 1, "invalid probability")
        else:
            require(span.coverage is None, "coverage on nonstatistical limit")
        output["interval"] = dict(
            asdict(span), low=low, high=high, meaning=roles[span.role]
        )
    return output


class Measurements:
    """Read-only licensed mathematics. Evidence decisions are a separate boundary."""

    def __init__(self, view: Scales, catalog, receipt):
        self._view = view
        from copy import deepcopy

        payload = json.dumps(
            catalog, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        )
        require(
            sha256(payload.encode()).hexdigest() == receipt,
            "changed catalog",
            "unknown",
        )
        self._catalog = deepcopy(catalog)
        parent = catalog["parent"]
        require(
            (parent["manifest"], parent["event"], parent["science"])
            == (view.key, view.selected["event"], view.key_data),
            "incompatible scientific receipt",
            "unknown",
        )
        self.receipt = receipt

    def guard(self):
        self._view.guard()

    def license(self, name):
        self.guard()
        grant = self._catalog["rules"].get(name)
        require(
            grant
            and grant["status"] == "licensed"
            and name in ("scale", "comparison", "difference", "evidence"),
            "unsupported operation",
            "out of scope",
        )
        return dict(
            silver=self.receipt,
            operation=name,
            rule=grant["identity"],
            dependencies=list(grant["dependencies"]),
            clauses=sorted(grant["evidence"]),
        )

    def scale(self, report: Observation, target):
        grounds = dict(report=asdict(report))
        try:
            grounds["method"] = self.license("scale")
            q = report.property
            e = report.event
            p = report.provenance
            require(
                all(
                    (
                        report.id,
                        e.id,
                        q.kind,
                        q.property,
                        q.bearer,
                        e.instrument or e.method,
                        p.reporter,
                        q.conditions,
                    )
                )
                and type(e.time) is int
                and all(k and v for k, v in q.conditions)
                and len(dict(q.conditions)) == len(q.conditions),
                "incomplete measurand or event",
                "unknown",
            )
            require(
                type(p.issued) is int and p.issued >= e.time,
                "report predates measurement",
            )
            g = self._view.ask(q.kind, report.reading.unit, target, "1")
            if g["status"] != "accepted":
                raise Gap("unknown", g["reason"], g.get("evidence"))
            region = self._catalog["domains"].get(g["kind"])
            require(region, "unsupported domain", "out of scope")
            if region["scope"] == "signed-direction":
                require(q.orientation, "missing direction convention", "unknown")
            grounds["dependency"] = dict(
                manifest=g["manifest"],
                event=g["event"],
                historical=g["historical"],
                source=g["source"],
                target=g["target"],
                mappings=[item["assertion"]["id"] for item in g["evidence"]],
            )
            output = normalize(report, g, region["scope"], self._catalog["intervals"])
            # VIM 2.16: this is a difference relative to the given reference only.
            if report.reference is not None:
                ref = report.reference
                require(
                    ref.unit == report.reading.unit,
                    "reference requires original unit",
                    "out of scope",
                )
                output["reported_difference_from_reference"] = str(
                    Fraction(output["value"])
                    - exact(ref.value, signed=region["scope"] == "signed-direction")
                    * Fraction(g["ratio"])
                )
            self.guard()
            return dict(
                status="accepted",
                arithmetic=output,
                evidence="unevaluated",
                grounds=grounds,
                scale=g["ratio"],
                scope="reported value only",
            )
        except Gap as exc:
            return dict(
                status=exc.status,
                reason=str(exc),
                grounds=grounds,
                opposition=exc.proof,
            )
        except (ValueError, TypeError, AttributeError, ZeroDivisionError) as exc:
            return dict(status="invalid", reason=str(exc), grounds=grounds)

    def model_rule(self):
        from copy import deepcopy

        return deepcopy(self._catalog["rules"]["difference"])

    @property
    def historical(self):
        return self._view.historical

    def observations(self, reports, *, budget=1_000_000):
        from .evidence import Review

        return Review(self, reports, budget=budget)

    def reason(self, report, target):
        """Require the ordinary Silver guard for any numerical use."""
        result = self.scale(report, target)
        if result["status"] != "accepted":
            raise Gap(result["status"], result["reason"], result["grounds"])
        return result


def compare_scope(left, right):
    x, y = left.property, right.property
    require(
        x.kind == y.kind and x.bearer == y.bearer and x.property == y.property,
        "different measurands",
        "incompatible",
    )
    require(
        x.orientation == y.orientation and dict(x.conditions) == dict(y.conditions),
        "different conditions or conventions",
        "incompatible",
    )
    require(
        left.event.time == right.event.time,
        "different observation times",
        "incompatible",
    )
    require(
        left.event.procedure == right.event.procedure and left.event.procedure,
        "different or missing procedure",
        "incompatible",
    )


def geometry(x, y):
    """Only explicit enclosures justify set operations on the underlying property."""
    a, b = x.get("interval"), y.get("interval")
    if not (a and b):
        return dict(relation="undetermined", reason="interval absent")
    if a["role"] != b["role"]:
        return dict(relation="undetermined", reason="different interval semantics")
    role = a["role"]
    left_low, left_high, right_low, right_high = map(
        Fraction, (a["low"], a["high"], b["low"], b["high"])
    )
    bounds = max(left_low, right_low), min(left_high, right_high)
    if role == "tolerance":
        return dict(
            relation="requirement", reason="specifications are not observations"
        )
    shared = bounds[0] <= bounds[1]
    if role == "statistical":
        return dict(
            relation="undetermined",
            geometry="overlap" if shared else "separate",
            reason="coverage is not a guarantee",
        )
    if not shared:
        return dict(relation="conflict", reason="disjoint warranted enclosures")
    return dict(
        relation="undetermined",
        geometry="overlap",
        intersection=list(map(str, bounds)),
        difference=[str(left_low - right_high), str(left_high - right_low)],
        reason="conditional closed enclosures only",
    )


def difference(x, y, model: DifferenceModel, rule):
    """Two-input GUM 5.2 linear specialization. No distribution or zero-covariance default."""
    if not (
        model.complete is True
        and model.scope
        and model.assumptions
        and all(model.assumptions)
        and model.basis
        and model.covariance is not None
    ):
        raise Gap("unknown", "missing covariance, model or budget")
    require(
        rule["model"] == "x-y" and list(model.sensitivities) == rule["sensitivity"],
        "unsupported model",
        "out of scope",
    )
    require(
        x["unit"] == y["unit"] and x["kind"] == y["kind"],
        "incompatible output basis",
        "incompatible",
    )

    def standard(r):
        u = r["uncertainty"]
        require(
            isinstance(u, dict) and u["mode"] == "standard",
            "standard uncertainty required",
            "unknown",
        )
        return Fraction(u["width"])

    u, v = map(standard, (x, y))
    cov = exact(model.covariance, signed=True)
    require(abs(cov) <= u * v, "covariance outside feasible range")
    a, b = map(Fraction, model.sensitivities)
    variance = (a * u) ** 2 + (b * v) ** 2 + 2 * a * b * cov
    result = dict(
        value=str(a * Fraction(x["value"]) + b * Fraction(y["value"])),
        variance=str(variance),
        basis=x["unit"],
        covariance_unit=x["unit"] + "^2",
        sensitivity=list(model.sensitivities),
    )
    n, d = isqrt(variance.numerator), isqrt(variance.denominator)
    result["standard"] = (
        str(Fraction(n, d))
        if n * n * variance.denominator == variance.numerator * d * d
        else dict(sqrt=str(variance))
    )
    return result
