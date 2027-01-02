"""Read-only adapters for the E-011 and E-012 readers. One shared event window."""
from collections import Counter
from dataclasses import fields, is_dataclass, MISSING
from typing import get_args, get_type_hints
from decimal import Decimal, localcontext
from fractions import Fraction
import json
from os.path import samestat
from pathlib import Path
import re
import sqlite3

from experiments.knowledge.registry import Registry
from experiments.knowledge.metrology.service import Review, connect, decode, dispatch
from src.metrology import Observation
from src.scientific import ScientificView

BASE = Path(".e007/e011/verified")
CHILD = Path(".e007/e012/verified17")
PROOF = "d15ae3f78ce94c14a49724d5e2177091"
PAGE = 10
DEMO = Path(__file__).parents[1] / "e012/reports.json"


class Reader:
    """Borrow only the digest-checked read protocol. No initialization or writer API."""

    path = Registry.path
    read = Registry.read
    load = Registry.load
    one = Registry.one
    rows = Registry.rows
    active = Registry.active

    def __init__(self, root):
        self.root = Path(root).resolve()
        self.objects = self.root / "objects"
        self.history = self.root / "history.sqlite"
        if not self.history.is_file():
            raise sqlite3.OperationalError("Registry unavailable")
        self.inode = self.history.stat()
        self.db = sqlite3.connect(self.history.as_uri() + "?mode=ro",
                                  uri=True, timeout=1)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA query_only=ON")


    def version(self):
        if not samestat(self.history.stat(), self.inode):
            raise ValueError("Registry replaced. Restart the inspector.")
        return self.db.execute("PRAGMA data_version").fetchone()[0]


def page(items, offset):
    return dict(items=items[offset:offset + PAGE], total=len(items),
                next=offset + PAGE if offset + PAGE < len(items) else None)


def tail(iri):
    return iri.rsplit("/", 1)[-1].rsplit("#", 1)[-1]


def candidates(view, word, role):
    """Preserve exact case for symbols. Long names may also match folded aliases."""
    if view.roles[role].get(word):
        return view.roles[role][word]
    return {iri for iri, record in view.data["records"].items()
            if record["role"] == role
            for meta in view.data["concepts"][iri]
            for alias in meta["aliases"]
            if len(alias) > 3 and alias != record.get("symbol")
            and alias.casefold() == word.casefold()}


def conversion(view, command):
    parts = command.split()
    if len(parts) not in (5, 7) or parts[3] != "to" or len(parts) == 7 and parts[5] != "as":
        raise ValueError("Use convert VALUE UNIT to UNIT [as KIND]")
    value = parts[1]
    if len(value) > 80 or not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]+)?|[0-9]+/[1-9][0-9]*)", value):
        raise ValueError("Use a bounded decimal or fraction with a positive denominator.")
    for position, role in [(2,"unit"), (4,"unit"), (6,"kind")]:
        if position >= len(parts):
            break
        word = parts[position]
        options = candidates(view, word, role)
        if not options:
            raise ValueError("Unknown " + role + ". Check case or search for an exact identifier.")
        if len(options) > 1:
            choices = []
            for iri in sorted(options)[:PAGE]:
                revised = parts.copy()
                revised[position] = iri
                choices.append(dict(label=tail(iri), command=" ".join(revised)))
            return dict(status="Ambiguous " + role + " · " + word, choices=choices,
                        reason=f"{len(choices)} of {len(options)} options shown. Use a full identifier for other matches.")
        parts[position] = next(iter(options))
    left, right = parts[2], parts[4]
    if len(parts) == 7:
        kind = parts[6]
    else:
        # Candidate selection only. Eligibility is decided by the reader.
        kinds = sorted({k for u, k in view.index if u in (left, right) and k})
        if len(kinds) > 1:
            kinds = sorted(k for u, k in view.index if u == left and k)
        if len(kinds) != 1:
            available = kinds or sorted({k for _, k in view.index if k})
            return dict(status="Select a quantity kind", choices=[
                dict(label=tail(k), command=command + " as " + k) for k in available[:PAGE]],
                reason="Supply as KIND or inspect the units with describe.")
        kind = kinds[0]
    result = view.ask(kind, left, right, value)
    result["selected_kind"] = kind
    result["requested_units"] = [left, right]
    if "output" in result:
        number = Fraction(result["output"]["value"])
        with localcontext() as ctx:
            ctx.prec = 15
            result["decimal_preview"] = str(Decimal(number.numerator) / number.denominator)
    return result


def form(schema):
    result = {}
    for field in fields(schema):
        kind = get_type_hints(schema)[field.name]
        args = get_args(kind)
        if type(None) in args:
            kind = args[0]
        result[field.name] = dict(required=field.default is MISSING,
            fields=form(kind) if is_dataclass(kind) else None,
            type=kind.__name__, choices=list(get_args(kind)) if kind.__name__ == "Literal" else [])
    return result


def validate(schema, row):
    """Reject type confusion before handing off to the closed decoder."""
    if type(row) is not dict:
        raise ValueError("Expected a record")
    hints = get_type_hints(schema)
    for key, value in row.items():
        kind = hints[key]
        if value is None and type(None) not in get_args(kind):
            raise ValueError("Missing " + key)
        if kind.__name__ == "Literal" and value not in get_args(kind):
            raise ValueError("Invalid selection for " + key)
        if type(None) in get_args(kind):
            if value is None:
                continue
            kind = get_args(kind)[0]
        if is_dataclass(kind):
            validate(kind, value)
        elif key in ("conditions", "dependencies", "traceability") and kind is not str:
            if type(value) is not list or len(value) > 32:
                raise ValueError("Expected a bounded list")
            for item in value:
                if key == "conditions":
                    if type(item) is not list or len(item) != 2 or not all(type(t) is str for t in item):
                        raise ValueError("Expected condition pairs")
                elif type(item) is not str:
                    raise ValueError("Expected text dependencies")
        elif kind in (str, bool, int) and type(value) is not kind:
            raise ValueError("Incorrect type for " + key)
        if isinstance(value, str) and (len(value) > 1024 or not value.strip()):
            raise ValueError("Empty or excessive field " + key)


def measure(reader, request):
    reports = request["reports"]
    mode = request["mode"]
    size = {"scale": 1, "evaluate": 1, "compare": 2, "difference": 2}[mode]
    if type(reports) is not list or len(reports) != size:
        raise ValueError("Wrong report count")
    names = [r["id"] for r in reports]
    if any(type(n) is not str or not n.strip() for n in names) or len(set(names)) != size:
        raise ValueError("Supply distinct report identifiers")
    for row in reports:
        validate(Observation, row)
    target = request["unit"]
    if type(target) is not str or not target.strip():
        raise ValueError("Supply a target unit")
    case = dict(reports=reports, unit=target, query=names, arithmetic_only=mode == "scale")
    if mode == "difference":
        model = request["model"]
        if set(model) != {"scope", "basis", "covariance", "complete", "sensitivities", "assumptions"}:
            raise ValueError("Incomplete model")
        if type(model["assumptions"]) is not list or type(model["sensitivities"]) is not list:
            raise ValueError("Supply lists for assumptions and sensitivities")
        if (type(model["complete"]) is not bool or
                not all(type(t) is str and t.strip() for t in model["assumptions"] + model["sensitivities"]
                        + [model["scope"], model["basis"], model["covariance"]])):
            raise ValueError("Provide explicit model inputs")
        case["model"] = dict(model, reports=names, target=target)
    elif "model" in request:
        raise ValueError("Select difference for a model")
    result = dispatch(reader, case)
    return dict(operation=mode, assessment="Arithmetic only" if mode == "scale" else
                "Private evidence review · conditional on supplied reports",
                **result)


def licenses(value):
    """Yield rule citations in reader grounds, excluding embedded user testimony."""
    if isinstance(value, dict):
        if "rule" in value and "silver" in value:
            yield value["rule"]
        for child in value.values():
            yield from licenses(child)
    elif isinstance(value, (list, tuple)):
        for child in value:
            yield from licenses(child)


class Workbench:
    def __init__(self, base=BASE, child=CHILD, proof=PROOF):
        self.base = Reader(base)
        self.proof = proof
        self.child = None
        try:
            self.child = Reader(child)
        except (sqlite3.Error, FileNotFoundError):
            pass
        self.window = None

    def close(self):
        self.base.db.close()
        if self.child:
            self.child.db.close()

    def select(self, history):
        token = (history, self.base.version(),
                 self.child and self.child.version())
        if self.window and token == self.window[0]:
            view, reader = self.window[1:]
            view.guard()
            return view, reader
        self.window = None
        reader = None
        if self.child:
            try:
                reader = connect(self.child, self.base, self.proof, history)
            except (ValueError, KeyError, OSError, sqlite3.Error, TypeError):
                pass
        view = reader._view if reader else ScientificView(self.base, history)
        self.window = token, view, reader
        return view, reader

    def query(self, request):
        history = request.get("event")
        offset = request.get("offset", 0)
        if type(request["command"]) is not str:
            raise ValueError("Expected a command")
        command = request["command"].strip()
        if (type(offset) is not int or not 0 <= offset <= 1000000 or
                history is not None and (type(history) is not int or not 1 <= history <= 2**63 - 1) or
                not command or len(command) > 2048):
            raise ValueError("Invalid event, page or command")
        active = self.base.active()
        view, reader = self.select(history)
        identity = dict(active=active, event=view.selected["event"], historical=view.historical,
                        manifest=view.key, scientific=view.key_data,
                        receipt=self.proof if reader else None,
                        metrology=reader.receipt if reader else "Unavailable · check child, receipt and parent event")
        if request.get("identity", identity) != identity:
            raise ValueError("Scope changed. Reopen the explorer.")
        result = self.run(view, reader, command, request, offset)
        view.guard()
        if active != self.base.active() or self.select(history)[0] is not view:
            raise ValueError("Registry changed. Reopen the explorer.")
        return dict(identity=identity, result=result)

    def run(self, view, reader, command, request, offset):
        data = view.data
        verb, _, term = command.partition(" ")
        term = term.strip()
        if verb == "search":
            return search(view, term, offset)
        if verb in ("describe", "ontology"):
            if not term:
                raise ValueError("Supply a name or identifier")
            if term in data["concepts"]:
                return describe(view, term, offset)
            return search(view, term, offset, auto=True)
        if verb == "convert":
            return conversion(view, command)
        if command == "sources":
            return data["sources"]
        if command == "coverage":
            result = coverage(data, reader)
            names = predicates(view)
            result["distinct_named_predicates"] = len(names)
            result["predicates_with_descriptions"] = len(names.intersection(data["concepts"]))
            return result
        if command == "events":
            return dict(event_count=self.base.one("SELECT COUNT(*) FROM events")[0],
                        events=self.base.rows("""
                SELECT seq, action, e.manifest, validation, passed,
                  EXISTS(SELECT 1 FROM revoked r WHERE r.manifest=e.manifest) AS revoked
                FROM events e LEFT JOIN validations v ON v.run=e.validation AND v.manifest=e.manifest
                ORDER BY seq LIMIT 100 OFFSET ?""", offset), releases={
                    n: p["source"].get("version", p["source"].get("url"))
                    for n, p in data["sources"].items()})
        if command == "boundary":
            return dict(boundary=data["boundary"], interpretation=data["interpretation"])
        if command == "rules" and not reader:
            raise ValueError("Measurement rules unavailable. Check the parent event and validation run.")
        if command == "rules":
            doc = reader._catalog
            return dict(rules=doc["rules"], publishers=doc["bronze"],
                        interpretations=page(list(doc["claims"].items()), offset),
                        relations=page(doc["links"], offset))
        if command == "scope":
            validate(Observation, request["reports"][0])
            return dict(scope=Review.scope(decode(request["reports"][0])))
        if command == "form":
            return form(Observation)
        if command == "demo":
            return json.loads(DEMO.read_bytes())
        if command == "measure":
            if not reader:
                raise ValueError("No verified measurement receipt for this event")
            result = measure(reader, request)
            # The reader returns rule identities with the scoped operations.
            ids = set(licenses(result))
            result["licensed_rules"] = {
                name: rule for name, rule in reader._catalog["rules"].items()
                if rule["identity"] in ids
            }
            return result
        if command == "check":
            return {}
        if command == "help":
            return dict(search_filters="unit, kind, dimension, prefix, property, class, individual, concept",
                        commands=["search TEXT", "describe TERM", "ontology TERM",
                                  "convert VALUE UNIT to UNIT [as KIND]", "measure",
                                  "why", "sources", "coverage", "events"])
        raise ValueError("Unknown command. Try help.")


def predicates(view):
    """Index predicate positions only, without promoting a role to a class."""
    if not hasattr(view, "reported_predicates"):
        names = set()
        for source in view.data["sources"].values():
            if "statements" in source:
                raw = view.store.read(source["statements"])
                # Only named IRIs at the start of a canonical [predicate, N3] pair.
                for match in re.finditer(rb'\["(https?://[^"\\]+)","', raw):
                    names.add(match[1].decode())
        view.reported_predicates = names
    return view.reported_predicates


def search(view, term, offset, auto=False):
    hits = []
    role, space, remainder = term.partition(" ")
    if space and role in {"unit", "kind", "dimension", "prefix", "class",
                         "individual", "property", "concept"}:
        term = remainder
    else:
        role = None
    needle = term.casefold()
    for iri, entries in view.data["concepts"].items():
        if role == "property":
            if iri not in predicates(view):
                continue
        elif role and not any(role in e["roles"] for e in entries):
            continue
        names = [tail(iri)] + [a for e in entries for a in e["aliases"]]
        if auto and any(term in e["aliases"] for e in entries):
            hits.append((0, iri))
            continue
        rank = min((0 if name == term else 1 if name.casefold() == needle else 2
                    for name in names if needle in name.casefold()), default=3)
        if rank < 3 or needle in iri.casefold():
            hits.append((rank, iri))
    hits.sort()
    if auto and offset == 0 and hits and (
            len(hits) == 1 or hits[0][0] < hits[1][0] and hits[0][0] < 2):
        return describe(view, hits[0][1], offset)
    result = page(hits, offset)
    items = []
    for _, iri in result["items"]:
        entries = view.data["concepts"][iri]
        labels = dict.fromkeys(alias for entry in entries for alias in entry["aliases"]
                               if needle in alias.casefold())
        items.append(dict(label=tail(iri), labels=list(labels)[:4], iri=iri,
                          roles=[e["roles"] for e in entries],
                          status=[e["status"] for e in entries]))
    result["items"] = items
    result["status"] = "Matching subjects" if hits else "Unknown in this named inventory"
    return result


def describe(view, iri, offset):
    data = view.data
    records = []
    for meta in data["concepts"][iri]:
        source = next(x for x in data["sources"].values() if x["source"]["sha256"] == meta["source"])
        # Decode just this subject in the verified canonical named-statement object.
        raw = view.store.read(source["statements"])
        marker = json.dumps(iri, ensure_ascii=False).encode() + b":["
        pos = raw.index(marker) + len(marker)
        # The canonical object has arrays of [predicate, N3 string] pairs.
        # JSON strings may contain escaped delimiters, so use the JSON decoder.
        decoder = json.JSONDecoder()
        while raw[pos:pos+1] != b"]":
            chunk = 4096
            while True:
                try:
                    pair, length = decoder.raw_decode(raw[pos:pos+chunk].decode("utf8", "ignore"))
                    break
                except json.JSONDecodeError:
                    if chunk >= len(raw) - pos:
                        raise
                    chunk *= 2
            predicate, value = pair
            records.append(dict(source=meta["source"], predicate=predicate, object=value))
            pos += len(raw[pos:pos+chunk].decode("utf8", "ignore")[:length].encode())
            if raw[pos:pos+1] == b",":
                pos += 1
    record = data["records"].get(iri, {})
    # Put typed links on the first page without merging equivalent publisher rows.
    records.sort(key=lambda row: (not row["object"].startswith("<"),
                     tail(row["predicate"]) not in {"type","quantityKind","hasQuantityKind",
                                                    "prefix","prefixes","conversionMultiplier",
                                                    "subClassOf","hasDimensionVector"}))
    return dict(subject=iri, testimony=data["concepts"][iri],
                publishers=[view.sources[m["source"]] for m in data["concepts"][iri]],
                interpretation={k:v for k,v in record.items() if k != "uses"},
                note="Publisher factors are testimony. Only eligible scoped mappings license conversions.",
                mappings=[view.explain(g) for (u,k),g in view.index.items() if u == iri],
                statements=page(records, offset))


def coverage(data, reader):
    roles = Counter()
    for entries in data["concepts"].values():
        roles.update({r for m in entries for r in m["roles"]})
    statuses = Counter(g["status"] for g in data["judgments"])
    for key in ("unknown", "conflicting"):
        statuses.setdefault(key, 0)
    descriptions = [m for entries in data["concepts"].values() for m in entries]
    result = dict(acquired=data["totals"], scoped_descriptions=len(descriptions),
                  deprecated_descriptions=sum(m["status"] == "deprecated" for m in descriptions),
                  named_statements=sum(c.get("named",0) for c in data["coverage"].values()),
                  anonymous_deferred=sum(c.get("anonymous_deferred",0) for c in data["coverage"].values()),
                  distinct_subjects_by_role=dict(roles),
                  records=dict(Counter(r["role"] for r in data["records"].values())),
                  deprecated_records=sum(r["deprecated"] for r in data["records"].values()),
                  mappings=dict(statuses),
                  eligible=sum(g["eligible"] for g in data["judgments"]),
                  available_sources=len(data["sources"]), by_digest=data["coverage"])
    if reader:
        doc = reader._catalog
        result["metrology"] = dict(interpretations=len(doc["claims"]), relations=len(doc["links"]),
                                   operations=list(doc["rules"]))
    return result
