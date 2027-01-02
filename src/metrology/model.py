"""Immutable source reports. A missing field is a gap in testimony."""

from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class Measurand:
    bearer: str
    property: str
    kind: str
    conditions: tuple[tuple[str, str], ...]
    orientation: str | None = None


@dataclass(frozen=True)
class QuantityValue:
    value: str
    unit: str


@dataclass(frozen=True)
class Event:
    id: str
    time: int | None
    instrument: str | None = None
    method: str | None = None
    procedure: str | None = None


@dataclass(frozen=True)
class Calibration:
    certificate: str
    instrument: str
    method: str
    start: int
    end: int
    source: str
    traceability: tuple[str, ...] = ()
    passed: bool | None = None


@dataclass(frozen=True)
class Provenance:
    reporter: str
    origin: str | None
    dependencies: tuple[str, ...] | None
    issued: int
    copied_from: str | None = None


@dataclass(frozen=True)
class Uncertainty:
    mode: Literal["standard", "expanded"]
    width: str
    factor: str | None = None
    coverage: str | None = None
    basis: str | None = None


@dataclass(frozen=True)
class Interval:
    role: Literal["guaranteed", "statistical", "tolerance"]
    low: str
    high: str
    basis: str
    coverage: str | None = None


@dataclass(frozen=True)
class Precision:
    """An attributed experimental standard deviation for stated replicate conditions."""

    dispersion: str
    conditions: str
    repeats: int
    record: str


@dataclass(frozen=True)
class Observation:
    """An attributed statement about a measurement, distinct from the event."""

    id: str
    property: Measurand
    event: Event
    reading: QuantityValue
    provenance: Provenance
    calibration: Calibration | None = None
    resolution: str | None = None
    uncertainty: Uncertainty | None = None
    interval: Interval | None = None
    precision: Precision | None = None
    accuracy: str | None = None
    reference: QuantityValue | None = None


@dataclass(frozen=True)
class DifferenceModel:
    """Explicitly supplied inputs for a two-term difference. Covariance is in target²."""

    reports: tuple[str, str]
    target: str
    covariance: str | None
    scope: str
    basis: str
    complete: bool
    sensitivities: tuple[str, str]
    # A caller must declare this independently of the provenance assessment.
    assumptions: tuple[str, ...]
