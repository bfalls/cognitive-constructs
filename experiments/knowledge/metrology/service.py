"""Bind a receipt to a verified conversion authority and decode caller-local reports."""

from src.metrology import (
    Calibration,
    DifferenceModel,
    Event,
    Interval,
    Measurand,
    Measurements,
    Observation,
    Precision,
    Provenance,
    QuantityValue,
    Review,
    Uncertainty,
)
from src.scientific import ScientificView

from .catalog import open_catalog


def connect(store, base, proof, history=None):
    view = ScientificView(base, history)
    key, document = open_catalog(store, view, proof)
    return Measurements(view, document, key)


def decode(data):
    """Closed report schema. No conversion, defaults for physical metadata or publication here."""
    fields = dict(data)
    for name, constructor in (
        ("property", Measurand),
        ("event", Event),
        ("reading", QuantityValue),
        ("provenance", Provenance),
        ("calibration", Calibration),
        ("interval", Interval),
        ("uncertainty", Uncertainty),
        ("precision", Precision),
        ("reference", QuantityValue),
    ):
        if fields.get(name) is None:
            continue
        values = dict(fields[name])
        for field in ("traceability", "dependencies", "conditions"):
            if values.get(field) is not None:
                if type(values[field]) not in (tuple, list):
                    raise ValueError("invalid list of " + field)
                values[field] = (
                    tuple(tuple(pair) for pair in values[field])
                    if field == "conditions"
                    else tuple(values[field])
                )
        fields[name] = constructor(**values)
    return Observation(**fields)


def dispatch(science, case):
    """One private clock scope per request. No report cache survives this call."""
    rows = [decode(item) for item in case["reports"]]
    target = case["unit"]
    names = tuple(case["query"])
    if case.get("arithmetic_only"):
        if (
            len(names) != 1
            or len(rows) != 1
            or names[0] != rows[0].id
            or case.get("audits")
            or case.get("model")
        ):
            raise ValueError("one report required")
        return science.scale(rows[0], target)
    review = Review(science, rows)
    for edit in case.get("audits", ()):
        # Audit instructions are local replay inputs. Network-facing auth is outside scope.
        review.audit(**edit)
    model = case.get("model")
    if model is not None:
        model = dict(model)
        for field in ("reports", "sensitivities", "assumptions"):
            model[field] = tuple(model[field])
        model = DifferenceModel(**model)
    return review.evaluate(names, target, model=model, tick=case.get("tick"))
