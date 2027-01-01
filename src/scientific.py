"""Consume immutable scientific Silver. No source parsing or ontology-specific arithmetic."""

from collections import defaultdict
from fractions import Fraction

from .quantities import convert


class ScientificView:
    def __init__(self, store, history=None):
        from experiments.knowledge import baseline
        from experiments.knowledge.science.build import fingerprint

        self.store = store
        self.selected = store.active()
        self.historical = history is not None
        if self.historical:
            event = store.one("SELECT manifest FROM events WHERE seq=?", history)
            if not event:
                raise ValueError("unknown historical event")
            self.selected = dict(event=history, active=event[0])
        self.key = self.selected["active"]
        self.guard()
        if not self.key:
            raise ValueError("no active view")
        manifest = baseline.verify(store, self.key)
        expected = baseline.profile()
        expected["science"] = fingerprint()
        if manifest["profile"] != expected or "science" not in manifest:
            raise ValueError("no compatible scientific build")
        self.key_data = manifest["science"]
        self.data = store.load(self.key_data)
        if (
            manifest.get("admitted") is not False
            or manifest.get("scope") != "experimental-silver"
        ):
            raise ValueError("nonexperimental scope")
        if self.data["schema"] != "scientific-silver/1":
            raise ValueError("unknown scientific schema")
        self.roles = defaultdict(lambda: defaultdict(set))
        self.index = {}
        for iri, item in self.data["records"].items():
            labels = {iri, iri.rsplit("/", 1)[-1]}
            for meta in self.data["concepts"][iri]:
                labels.update(meta["aliases"])
            for label in labels:
                self.roles[item["role"]][label].add(iri)
        self.by_id = {r["id"]: r for r in self.data["judgments"]}
        self.sources = {
            v["source"]["sha256"]: v["source"] for v in self.data["sources"].values()
        }
        for result in self.data["judgments"]:
            pair = (result["subject"], result["kind"])
            if pair in self.index:
                raise ValueError("ambiguous scoped interpretation")
            self.index[pair] = result

    def guard(self):
        if not self.historical and self.store.active() != self.selected:
            raise ValueError("view changed, reopen")
        if self.store.one("SELECT 1 FROM revoked WHERE manifest=?", self.key):
            raise ValueError("withdrawn manifest")

    def resolve(self, form, role):
        candidates = self.roles[role].get(form, set())
        if len(candidates) != 1:
            raise ValueError("ambiguous or unknown " + role + ": " + form)
        return next(iter(candidates))

    def explain(self, grant):
        data = self.data
        result = dict(
            assertion=grant,
            source=self.sources[data["records"][grant["subject"]]["source"]],
            evidence={
                k: data["records"][k]
                for k in grant["dependencies"]
                if k in data["records"]
            },
            standards=data["authority"]["sources"],
        )
        result["policy"] = data["policy"]
        result["proofs"] = [
            self.explain(self.by_id[x])
            for x in grant["dependencies"]
            if x in self.by_id
        ]
        result["reference_rows"] = [
            base["row"]
            for base in data["authority"]["bases"].values()
            if base["vector"] == (grant.get("dimension") or "").rsplit("/", 1)[-1]
            and grant.get("dimension")
        ]
        result["statements"] = next(
            s["statements"]
            for s in data["sources"].values()
            if s["source"]["sha256"] == result["source"]["sha256"]
        )
        result["standards"] = data["standards"]
        result["scope"] = data["admission"]
        if data["view"] in grant["dependencies"]:
            result["external_definition"] = data["boundary"]
            result["external_source"] = data["sources"]["projection"]["source"]
        return result

    def ask(self, kind, start, end, value):
        try:
            self.guard()
            k = self.resolve(kind, "kind")
            pair = [self.resolve(x, "unit") for x in (start, end)]
            grants = [self.index.get((u, k)) or self.index.get((u, None)) for u in pair]
            if any(not g or g["kind"] != k or not g["eligible"] for g in grants):
                return dict(
                    status="withheld",
                    historical=self.historical,
                    manifest=self.key,
                    event=self.selected["event"],
                    reason="requires two licensed mappings for the selected kind",
                    evidence=[self.explain(g) if g else None for g in grants],
                )
            left, right = grants
            for field in ("dimension", "reference", "rule"):
                if left[field] != right[field]:
                    raise ValueError("incompatible " + field)
            ratio = Fraction(left["scale"]) / Fraction(right["scale"])
            payload = convert({"value": value}, ratio)
            self.guard()
            return dict(
                status="accepted",
                manifest=self.key,
                event=self.selected["event"],
                historical=self.historical,
                kind=k,
                source=pair[0],
                target=pair[1],
                original=value,
                ratio=str(ratio),
                output=payload,
                evidence=list(map(self.explain, grants)),
            )
        except (ValueError, ZeroDivisionError) as exc:
            return dict(status="withheld", reason=str(exc))
