"""A report-side adapter to the finite kernel. No observations enter scientific baselines."""

import json
from dataclasses import asdict
from fractions import Fraction
from hashlib import sha256
from types import MappingProxyType

from ..kernel import (
    Audit,
    Claim,
    Concept,
    Evidence,
    Incomplete,
    Kernel,
    Policy,
    Rule,
    Source,
)
from .operations import Gap, compare_scope, difference, geometry, require


def mark(record):
    return sha256(
        json.dumps(asdict(record), sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def identity(row):
    q, e = row.property, row.event
    return (
        q.bearer,
        q.property,
        q.kind,
        tuple(sorted(q.conditions)),
        q.orientation,
        e.time,
        e.procedure,
    )


def integrity(row):
    """Return a reason to suspend the scientific use. The testimony stays available."""
    ev, cert, origin = row.event, row.calibration, row.provenance
    if not origin.origin or origin.dependencies is None or not all(origin.dependencies):
        return "undeclared origin or upstream inventory"
    if (
        not ev.procedure
        or not ev.method
        or not ev.instrument
        or type(ev.time) is not int
    ):
        return "missing observation conditions"
    if not cert or cert.passed is not True:
        return "calibration absent or failed"
    if (
        not cert.certificate
        or not cert.source
        or (cert.instrument, cert.method) != (ev.instrument, ev.method)
    ):
        return "calibration outside procedure"
    if not (
        type(cert.start) is int
        and type(cert.end) is int
        and cert.start <= ev.time < cert.end
    ):
        return "calibration outside event time"
    if not cert.traceability or not all(cert.traceability):
        return "missing traceability statement"
    return None


def roots(row):
    src = row.provenance
    refs = set(src.dependencies or ())
    refs.add("reporter:" + src.reporter)
    refs.add("event:" + row.event.id)
    if row.event.instrument:
        refs.add("device:" + row.event.instrument)
    if row.calibration:
        refs.add("certificate:" + row.calibration.certificate)
        refs.add("issuer:" + row.calibration.source)
        refs.update(row.calibration.traceability)
    return tuple(sorted(refs))


class Review:
    """Finite local report scope. No global journal. Callers authenticate audit actors."""

    def __init__(self, science, reports, *, budget=1_000_000):
        self.science = science
        self.rows = {}
        self.support = {}
        self.blockers = {}
        self.proofs = {}
        self.scopes = {}
        principals = []
        batch = []
        rules = []
        self.tick = 0
        events = {}
        certificates = {}
        owners = {}
        for row in reports:
            require(bool(row.id), "report identifier")
            if row.id in self.rows:
                require(self.rows[row.id] == row, "report identifier collision")
                continue
            self.rows[row.id] = row
            key = row.id
            context = identity(row)
            if events.setdefault(row.event.id, (context, row.event)) != (
                context,
                row.event,
            ):
                raise ValueError("incompatible measurement event identity")
            prov = row.provenance
            if prov.copied_from:
                parent = self.rows.get(prov.copied_from)
                require(
                    parent
                    and parent.id != key
                    and parent.event == row.event
                    and parent.property == row.property
                    and parent.calibration == row.calibration
                    and parent.reading == row.reading
                    and parent.provenance.issued <= prov.issued,
                    "unresolved copy or changed value",
                )
                require(
                    all(
                        getattr(row, k) == getattr(parent, k)
                        for k in (
                            "resolution",
                            "uncertainty",
                            "interval",
                            "precision",
                            "accuracy",
                            "reference",
                        )
                    ),
                    "altered copied fields",
                )
            group = self.scopes.setdefault(context, "context:" + str(len(self.scopes)))
            self.support[key] = group
            holder = "report:" + key
            source = "issuer:" + key
            # Origin membership is an evidence claim. Shared event and upstream nodes
            # forbid spurious level-1 pairs, including re-expressions of a datum.
            principals.append(
                Source(source, prov.origin, ("reported", "joint"), upstream=roots(row))
            )
            self.blockers[key] = integrity(row)
            if prov.copied_from and self.blockers.get(prov.copied_from):
                self.blockers[key] = "ineligible parent"
            eligible = self.blockers[key] is None
            event_time = row.event.time if type(row.event.time) is int else None
            report = Claim("reported", key, event_time)
            joint = Claim("joint", group, event_time)
            batch.append(
                Evidence(
                    holder,
                    source,
                    report,
                    mark(row),
                    issued=prov.issued,
                    resolved=eligible,
                )
            )
            related = "witness:" + key
            batch.append(
                Evidence(
                    related,
                    source,
                    joint,
                    mark(row),
                    issued=prov.issued,
                    resolved=eligible,
                    copied_from="witness:" + prov.copied_from
                    if prov.copied_from
                    else None,
                )
            )
            need = [report]
            if row.calibration:
                cert = row.calibration
                tag = "certificate:" + cert.certificate
                if certificates.setdefault(tag, cert) != cert:
                    raise ValueError("conflicting calibration record")
                if tag not in owners:
                    owners[tag] = cert
                    principals.append(
                        Source("issuer:" + tag, cert.source, ("calibrated",))
                    )
                    batch.append(
                        Evidence(
                            tag,
                            "issuer:" + tag,
                            Claim("calibrated", tag, negative=cert.passed is False),
                            mark(cert),
                            resolved=cert.passed is not None,
                        )
                    )
                need.append(Claim("calibrated", tag))
            if prov.copied_from:
                need.append(self.proofs[prov.copied_from])
            goal = Claim("usable", key, event_time)
            self.proofs[key] = goal
            rules.append(Rule("license:" + key, tuple(need), goal))
        if not self.rows:
            raise ValueError("empty evidence view")
        self.rows = MappingProxyType(self.rows)
        ids = tuple(self.rows)
        concepts = [
            Concept("reported", ids),
            Concept("usable", ids),
            Concept("joint", tuple(self.scopes.values()), level=1),
        ]
        if owners:
            concepts.append(Concept("calibrated", tuple(owners)))
        self._kernel = Kernel(
            Policy(tuple(concepts), tuple(principals), tuple(rules), budget=budget)
        )
        self._pending = False
        try:
            self.tick = self._kernel.revise(
                "steward", 0, "import private testimony", tuple(batch)
            )
        except Incomplete:
            self._pending = True

    @staticmethod
    def scope(row):
        return mark(row.property)

    def audit(self, actor, expected, reason, target, withdraw=True):
        """Target a specific report or calibration. Include all copies and shared uses."""
        require(
            reason and target.startswith(("report:", "certificate:")), "invalid audit"
        )
        if self._pending:
            raise Incomplete("pending evidence batch")
        if target.startswith("report:") and target[7:] not in self.rows:
            raise ValueError("unknown report")
        affected = set()
        for row in self.rows.values():
            if (
                target == "report:" + row.id
                or (
                    row.calibration
                    and target == "certificate:" + row.calibration.certificate
                )
                or target in (row.provenance.dependencies or ())
            ):
                affected.add(row.id)
        for row in self.rows.values():
            if row.provenance.copied_from in affected:
                affected.add(row.id)
        ids = {target} | {"witness:" + name for name in affected}
        edits = tuple(
            Audit("audit:" + str(expected + 1) + ":" + k, k, reason, withdraw)
            for k in sorted(ids)
        )
        try:
            self.tick = self._kernel.revise(actor, expected, reason, edits)
        except Incomplete:
            self._pending = True
            raise
        return self.tick

    def _proof(self, key, tick):
        row = self.rows[key]
        answer = self._kernel.evaluate(self.proofs[key], tick=tick)
        version = answer.snapshot
        report = "report:" + key
        cert = "certificate:" + row.calibration.certificate if row.calibration else None
        trace = version.trace
        return dict(
            id=key,
            event=row.event.id,
            instant=row.event.time,
            content=mark(row),
            origin=row.provenance.origin,
            upstream=roots(row),
            tick=version.tick,
            judgment=answer.judgment,
            blocker=self.blockers[key],
            checks={k: trace.checks.get(k) for k in (report, cert) if k},
            interventions=[asdict(x) for x in version.records if isinstance(x, Audit)],
            route=[
                dict(rule=r.rule.id if r.rule else None, evidence=list(r.evidence))
                for r in version.trace.warrants.get(self.proofs[key], ())
            ],
            reason=version.reason,
            actor=version.actor,
        )

    def evaluate(self, keys, target, *, model=None, tick=None):
        """Return a new explanation for this snapshot. Do not reuse a derived result."""
        keys = tuple(keys)
        grounds = dict(
            reports=list(keys),
            unit=target,
            historical=tick is not None or self.science.historical,
        )
        try:
            if self._pending or len(keys) > 2:
                raise Gap("incomplete", "pending rebuild or unsupported arity")
            require(len(keys) >= 1, "missing reports", "unknown")
            grounds["policy"] = self.science.license("evidence")
            at = self.tick if tick is None else tick
            proofs = grounds["proofs"] = [self._proof(i, at) for i in keys]
            if any(p["judgment"] != "A" for p in proofs):
                if any(p["judgment"] == "incomplete" for p in proofs):
                    raise Gap("incomplete", "evaluation interrupted")
                raise Gap("unknown", "missing or withdrawn witness")
            reports = [self.rows[i] for i in keys]
            views = grounds["inputs"] = []
            for record in reports:
                converted = self.science.scale(record, target)
                if converted["status"] != "accepted":
                    raise Gap(
                        converted["status"],
                        converted["reason"],
                        converted.get("grounds"),
                    )
                views.append(converted)
            self.science.guard()
            if len(reports) == 1:
                require(model is None, "two inputs required")
                return dict(
                    status="supported",
                    grounds=grounds,
                    claim="licensed reading under stated controls",
                    output=views[0]["arithmetic"],
                )
            grounds["comparison"] = self.science.license("comparison")
            left, right = reports
            compare_scope(left, right)
            check = self._kernel.evaluate(
                Claim("joint", self.support[left.id], left.event.time), tick=at
            )
            if check.pending:
                raise Gap("incomplete", "evidence budget")
            routes = check.snapshot.trace.warrants.get(check.query, ())
            pair = {"witness:" + x for x in keys}
            independent = any(
                set(r.evidence) == pair and len(pair) == 2 for r in routes
            )
            grounds["kernel_pair"] = dict(
                label=check.judgment,
                matching_witnesses=sorted(pair) if independent else [],
                claim="two provenance-disjoint reports exist for this scope",
            )
            x, y = [v["arithmetic"] for v in views]
            status = "independent" if independent else "dependent"
            if left.event.id == right.event.id and x["value"] != y["value"]:
                return dict(
                    status="conflict",
                    grounds=grounds,
                    relation="same event with different reported values",
                    support="dependent",
                )
            if model is not None:
                rule = self.science.model_rule()
                grounds["law"] = self.science.license("difference")
                require(
                    tuple(model.reports) == tuple(keys) and model.target == target,
                    "model binding",
                )
                require(
                    model.scope == mark(left.property),
                    "model does not identify the stated measurand",
                    "incompatible",
                )
                if status == "dependent" and model.covariance is not None:
                    from .operations import exact

                    if exact(model.covariance, signed=True) == 0:
                        require(
                            "shared components evaluated" in model.assumptions,
                            "unresolved shared component",
                            "unknown",
                        )
                require(
                    left.event.id != right.event.id,
                    "same observation reused",
                    "unknown",
                )
                grounds["model"] = asdict(model)
                result = difference(x, y, model, rule)
                self.science.guard()
                return dict(
                    status="accepted",
                    grounds=grounds,
                    output=result,
                    support=status,
                    claim="arithmetic conditional on supplied model only",
                )
            relation = geometry(x, y)
            self.science.guard()
            return dict(
                status=relation["relation"],
                support=status,
                grounds=grounds,
                same_event=left.event.id == right.event.id,
                estimate_order="same numeral"
                if x["value"] == y["value"]
                else "lower"
                if Fraction(x["value"]) < Fraction(y["value"])
                else "higher",
                scope="relation of testimony, physical equality undecided",
                **relation,
            )
        except (
            Gap,
            Incomplete,
            KeyError,
            ValueError,
            TypeError,
            ZeroDivisionError,
            LookupError,
        ) as exc:
            state = (
                exc.status
                if isinstance(exc, Gap)
                else "incomplete"
                if isinstance(exc, Incomplete)
                else "unknown"
            )
            if "inputs" in grounds:
                grounds["inputs"] = [r["grounds"] for r in grounds["inputs"]]
            return dict(status=state, grounds=grounds, reason=str(exc))
