"""Finite, single-view Stage 3 reference kernel. Callers authenticate principals."""
from copy import deepcopy
from dataclasses import dataclass, fields, replace
from itertools import combinations
from threading import Lock


@dataclass(frozen=True, order=True)
class Claim:
    predicate: str
    subject: str
    time: int | None = None
    values: tuple[int, ...] = ()
    negative: bool = False

    def opposite(self):
        return replace(self, negative=not self.negative)


@dataclass(frozen=True)
class Concept:
    id: str
    subjects: tuple[str, ...]
    roles: tuple[str, ...] = ()
    unique: bool = False
    level: int = 2
    check: str = "obtain independent observation"


@dataclass(frozen=True)
class Source:
    id: str
    origin: str | None
    permits: tuple[str, ...]
    delegates: tuple[str, ...] = ()


@dataclass(frozen=True)
class Evidence:
    id: str
    source: str
    claim: Claim
    report: str
    issued: int | None = None
    resolved: bool = True


@dataclass(frozen=True)
class Rule:
    id: str
    premises: tuple[Claim, ...]
    head: Claim
    # Comparisons reference slots of the first premise, or a constant.
    comparison: str = ""
    left: int = 0
    right: int | None = None
    constant: int = 0
    transition: bool = False

    def matches(self):
        if not self.comparison:
            return True
        values = self.premises[0].values
        a = values[self.left]
        b = self.constant if self.right is None else values[self.right]
        return {"<": a < b, ">": a > b, "<=": a <= b,
                ">=": a >= b, "=": a == b}[self.comparison]


@dataclass(frozen=True)
class Audit:
    id: str
    target: str
    basis: str
    disable: bool = True


@dataclass(frozen=True)
class Policy:
    concepts: tuple[Concept, ...]
    sources: tuple[Source, ...]
    rules: tuple[Rule, ...]
    holder: str = ""
    clock: str = "local"
    budget: int = 1_000_000


@dataclass(frozen=True)
class Route:
    evidence: tuple[str, ...] = ()
    rule: Rule | None = None


@dataclass(frozen=True)
class Trace:
    support: dict[Claim, tuple[Route, ...]]
    warrants: dict[Claim, tuple[Route, ...]]
    depth: dict[Claim, int]
    checks: dict[str, tuple[str | None, str]]
    inspections: int


@dataclass(frozen=True)
class Revision:
    tick: int
    actor: str
    reason: str
    policy: Policy
    records: tuple[Evidence | Audit, ...]
    trace: Trace


@dataclass(frozen=True)
class Answer:
    query: Claim
    judgment: str
    snapshot: Revision
    follow_up: str
    pending: bool = False


class Incomplete(Exception):
    """No candidate state published."""


def validate_claim(claim, concepts):
    if type(claim) is not Claim or claim.predicate not in concepts:
        raise ValueError("unknown predicate")
    concept = concepts[claim.predicate]
    if (claim.subject not in concept.subjects or type(claim.negative) is not bool
            or (claim.time is not None and type(claim.time) is not int)
            or type(claim.values) is not tuple or len(claim.values) != len(concept.roles)
            or any(type(x) is not int for x in claim.values)):
        raise ValueError("invalid context or arguments")


def index(items):
    result = {}
    for item in items:
        if type(item.id) is not str or not item.id or item.id in result:
            raise ValueError("missing or duplicate identity")
        result[item.id] = item
    return result


def require_immutable(value):
    if type(value) in (str, int, bool, type(None)):
        return
    if type(value) is tuple:
        for element in value:
            require_immutable(element)
    elif type(value) in (Policy, Source, Rule, Concept, Evidence, Audit, Claim):
        for field in fields(value):
            require_immutable(getattr(value, field.name))
    else:
        raise TypeError("expected immutable record or tuple")


def validate(policy):
    require_immutable(policy)
    if type(policy.holder) is not str or type(policy.clock) is not str or not policy.clock or type(policy.budget) is not int or policy.budget < 0:
        raise ValueError("invalid clock or budget")
    concepts = index(policy.concepts)
    index(policy.sources)
    index(policy.rules)
    for concept in policy.concepts:
        if (len(set(concept.roles)) != len(concept.roles)
                or not all(type(tag) is str and tag for tag in (*concept.subjects, *concept.roles))):
            raise ValueError("invalid identity or role")
        if (concept.level not in (1, 2, 3) or not concept.subjects
                or (concept.level == 3) != bool(policy.holder)):
            raise ValueError("invalid protection or scope")
    for source in policy.sources:
        if source.id in ("checker", "steward") or (source.origin is not None and type(source.origin) is not str):
            raise ValueError("reserved principal or invalid origin")
        if not set(source.permits) <= concepts.keys():
            raise ValueError("unknown permission")
    for rule in policy.rules:
        if not rule.premises or rule.id.startswith("@"):
            raise ValueError("ungrounded rule")
        for atom in (*rule.premises, rule.head):
            validate_claim(atom, concepts)
        times = {p.time for p in (*rule.premises, rule.head) if p.time is not None}
        if len(times) > 1 and not rule.transition:
            raise ValueError("undeclared time mapping")
        if rule.comparison:
            if min(rule.left, rule.right or 0) < 0:
                raise ValueError("negative role")
            try:
                rule.matches()
            except (KeyError, IndexError) as error:
                raise ValueError("unsupported comparison or slot") from error
    return concepts


def roots_for(policy, records, concepts):
    sources = index(policy.sources)
    disabled = {}
    for record in records:
        if isinstance(record, Audit):
            disabled[record.target] = record.disable

    groups = {}
    checks = {}
    for item in records:
        if isinstance(item, Audit):
            continue
        source = sources[item.source]
        claim = item.claim
        validate_claim(claim, concepts)
        if disabled.get(item.id):
            reason = "invalidated"
        elif claim.predicate not in source.permits:
            reason = "outside policy"
        elif not item.resolved:
            reason = "unresolved context"
        elif not source.origin:
            reason = "unverified origin"
        else:
            reason = "eligible"
            groups.setdefault(claim, []).append(item.id)
        checks[item.id] = (source.origin, reason)

    roots = {}
    for claim, ids in groups.items():
        count = 2 if concepts[claim.predicate].level == 1 else 1
        bundles = tuple(Route(bundle) for bundle in combinations(sorted(ids), count)
                        if len({checks[i][0] for i in bundle}) == count)
        if bundles:
            roots[claim] = bundles
    return roots, checks


def rebuild(policy, records, concepts, query=None):
    roots, checks = roots_for(policy, records, concepts)
    rules = list(policy.rules)
    domain = set(roots)
    if query is not None:
        domain.add(replace(query, negative=False))
    for rule in rules:
        domain.update(rule.premises)
        domain.add(rule.head)
    candidates = sorted(domain, key=repr)
    for atom in candidates:
        if atom.negative or not concepts[atom.predicate].unique:
            continue
        for other in candidates:
            if other.values != atom.values and replace(atom, values=other.values) == other:
                rules.append(Rule("@unique", (atom,), other.opposite()))
    rules.sort(key=lambda rule: (rule.id, repr(rule)))
    inspections = 0

    def closure(blocked):
        nonlocal inspections
        seeds = {p: paths for p, paths in roots.items() if p not in blocked}
        depth = dict.fromkeys(seeds, 0)
        round_number = 0
        while True:
            routes = {p: list(paths) for p, paths in seeds.items()}
            for rule in rules:
                inspections += 1
                if inspections > policy.budget:
                    raise Incomplete("pending closure", rule.id)
                if (rule.head not in blocked and rule.matches()
                        and all(p in depth for p in rule.premises)):
                    routes.setdefault(rule.head, []).append(Route(rule=rule))
            added = routes.keys() - depth.keys()
            if not added:
                return {p: tuple(v) for p, v in routes.items()}, depth
            round_number += 1
            for p in sorted(added, key=repr):
                depth[p] = round_number

    support, _ = closure(set())
    blocked = {p for p in support if p.opposite() in support}
    warrants, depth = closure(blocked)
    return Trace(support, warrants, depth, checks, inspections)


class Kernel:
    """One authenticated view. Never join histories across holders."""

    def __init__(self, policy: Policy):
        validate(policy)
        self._lock = Lock()
        self._pending = None
        self._history = [Revision(0, "steward", "initial", policy, (),
                                  Trace({}, {}, {}, {}, 0))]

    def _read(self, holder):
        if self._history[0].policy.holder != holder:
            raise PermissionError("scope")

    def history(self, holder=""):
        with self._lock:
            self._read(holder)
            return deepcopy(tuple(self._history))

    def revise(self, actor, expected, reason, batch=(), *, policy=None, holder=""):
        with self._lock:
            self._read(holder)
            old = self._history[-1]
            if expected != old.tick or not reason or type(reason) is not str or type(actor) is not str:
                raise ValueError("stale snapshot or missing cause")
            if policy is not None and (actor != "steward" or holder != policy.holder):
                raise PermissionError("foundational edit")
            settings = old.policy if policy is None else policy
            concepts = validate(settings)
            if settings.concepts != old.policy.concepts or settings.clock != old.policy.clock:
                raise ValueError("new interpretation requires separate view")
            if any(a.origin != b.origin or a.id != b.id
                   for a, b in zip(settings.sources, old.policy.sources, strict=True)):
                raise ValueError("origin replacement")
            records = index(old.records)
            sources = index(settings.sources)
            if settings.holder and actor not in (holder, "steward", "checker"):
                raise PermissionError("holder write")
            batch = tuple(batch)
            for item in batch:
                require_immutable(item)
                if isinstance(item, Evidence):
                    if (item.source not in sources or type(item.report) is not str or not item.report
                            or type(item.resolved) is not bool
                            or (item.issued is not None and type(item.issued) is not int)):
                        raise ValueError("invalid report")
                    if actor not in (item.source, "steward", *sources[item.source].delegates):
                        raise PermissionError("source impersonation")
                    validate_claim(item.claim, concepts)
                elif isinstance(item, Audit):
                    if actor != "checker":
                        raise PermissionError("audit")
                    if (not item.basis or type(item.disable) is not bool
                            or not isinstance(records.get(item.target), Evidence)):
                        raise ValueError("invalid audit")
                else:
                    raise TypeError("unsupported submission")
                if type(item.id) is not str or not item.id or records.setdefault(item.id, item) != item:
                    raise ValueError("conflicting record ID")
            # A retry may raise the work limit, but must address the same inputs.
            candidate = (actor, batch, replace(settings, budget=0))
            if self._pending and candidate != self._pending:
                raise Incomplete("retry pending batch first")
            inputs = tuple(records.values())
            try:
                trace = rebuild(settings, inputs, concepts)
            except Incomplete:
                self._pending = candidate
                raise
            self._history.append(Revision(expected + 1, actor, reason, settings, inputs, trace))
            self._pending = None
            return expected + 1

    def evaluate(self, query, tick=None, holder=""):
        with self._lock:
            self._read(holder)
            if tick is not None and (type(tick) is not int or not 0 <= tick < len(self._history)):
                raise LookupError("snapshot unavailable")
            snapshot = deepcopy(self._history[-1 if tick is None else tick])
            concept = index(snapshot.policy.concepts)
            validate_claim(query, concept)
            if tick is None and self._pending:
                return Answer(query, "incomplete", snapshot, "retry evaluation", True)
            if concept[query.predicate].unique:
                try:
                    trace = rebuild(snapshot.policy, snapshot.records, concept, query)
                except Incomplete:
                    return Answer(query, "incomplete", snapshot, "retry query", True)
                snapshot = replace(snapshot, trace=trace)
            s = snapshot.trace.support
            w = snapshot.trace.warrants
            opposite = query.opposite()
            if query in s and opposite in s:
                label = "C"
            elif query in w:
                label = "A"
            elif opposite in w:
                label = "R"
            else:
                label = "U"
            challenged = any(isinstance(item, Evidence) and item.claim == opposite
                             and snapshot.trace.checks[item.id][1] == "outside policy"
                             for item in snapshot.records)
            return Answer(query, label, snapshot,
                          concept[query.predicate].check if challenged or label in ("C", "U") else "")
