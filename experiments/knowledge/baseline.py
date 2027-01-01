"""Full reference build. No cross-release evidence joins or serving side effects."""

from collections import Counter, defaultdict
from dataclasses import asdict
import re
from pathlib import Path
import platform
import subprocess
import sys

import pyparsing
import rdflib

from experiments.e007 import bridge, bronze, silver
from .sources import inputs

ROOT = Path(__file__).resolve().parents[2]


def profile():
    files = [
        "experiments/e007/" + n
        for n in (
            "bronze.py",
            "silver.py",
            "bridge.py",
            "requirements.txt",
            "manifest.json",
        )
    ]
    files += [
        "src/kernel.py",
        "experiments/knowledge/baseline.py",
        "experiments/knowledge/sources.py",
    ]
    return dict(
        python=platform.python_version(),
        rdflib=rdflib.__version__,
        pyparsing=pyparsing.__version__,
        files={f: bronze.digest((ROOT / f).read_bytes()) for f in files},
        mapping="E-007/Silver-1",
        rule="subclass-transitivity-v1",
        policy="isolated-technical-review-v1",
        interpretation="single-artifact-v1",
    )


def index(rows, entries):
    """Index available review witnesses, including alternate paths and shared origins."""
    edges = defaultdict(set)
    routes = []
    coverage = {}
    ids = {row["id"] for row in rows}
    if len(ids) != len(rows):
        raise ValueError("identity collision")
    for entry in entries:
        release = entry["sha256"]
        edges[entry["ontology"]].add(release)
        evidence = [r for r in rows if r.get("release") == release]
        (meta,) = [r for r in rows if r["id"] == release]
        if len(evidence) != meta["triples"] or meta["manifest"] != entry:
            raise ValueError("unaccounted source")
        coverage[release] = dict(Counter(r["status"] for r in evidence))
        for dep in meta["dependencies"].values():
            edges[dep].add(release)
        for row in evidence:
            edges[release].add(row["id"])
            if "assertion" in row:
                if row["assertion"] not in ids:
                    raise ValueError("dangling assertion")
                # A cross-source content ID fans out to both views on a mapping edit.
                # Withdrawal of a report reaches only its own scoped interpretation.
                scoped = silver.identity("assertion", release, row["assertion"])
                edges[row["id"]].add(scoped)
                edges[row["assertion"]].add(scoped)
    reviewed = {e["sha256"]: e for e in bronze.manifest()}
    views = {}
    for entry in entries:
        release = entry["sha256"]
        if entry != reviewed.get(release):
            views[release] = "unreviewed"
            continue
        revision = bridge.admit(rows, {release}, transitive=True).history()[-1]
        trace = revision.trace
        local = {r["id"]: r for r in rows if r.get("release") == release}
        rules = {r.id for r in revision.policy.rules}

        def key(goal):
            return silver.identity("view", release, asdict(goal))

        for goal, paths in trace.warrants.items():
            bridge.explanation(trace, goal)
            conclusion = key(goal)
            for path in paths:
                parents = list(path.evidence)
                if any(
                    local[e]["status"] != "supported"
                    or local[e].get("role") != "subclass"
                    for e in parents
                ):
                    raise ValueError("out of scope evidence")
                for item in parents:
                    scoped = silver.identity(
                        "assertion", release, local[item]["assertion"]
                    )
                    edges[scoped].add(conclusion)
                if path.rule:
                    rule = path.rule
                    if rule.id not in rules or rule.head != goal:
                        raise ValueError("unknown rule instance")
                    instance = silver.identity("rule", release, rule.id)
                    parents.append(instance)
                    edges[rule.id].add(instance)
                    edges["subclass-transitivity-v1"].add(rule.id)
                    for premise in rule.premises:
                        if premise not in trace.warrants:
                            raise ValueError("ungrounded premise")
                        edges[key(premise)].add(instance)
                if not parents:
                    raise ValueError("empty justification")
                route = silver.identity("route", conclusion, parents)
                routes.append(
                    dict(
                        id=route,
                        conclusion=conclusion,
                        goal=asdict(goal),
                        via=parents,
                        view=release,
                        origin=entry["ontology"],
                    )
                )
                for ref in parents:
                    edges[ref].add(route)
                edges[route].add(conclusion)
        views[release] = dict(warrants=len(trace.warrants), rules=len(rules))

    return dict(
        reverse={k: sorted(v) for k, v in edges.items()},
        routes=sorted(routes, key=lambda x: x["id"]),
        views=views,
        coverage=coverage,
    )


def compile_full(store, lock):
    spec = store.load(lock)
    if spec.get("schema") == 2:
        from .science.build import extend
        return extend(store, spec, compile_full)
    if spec["schema"] != 1 or not spec["sources"]:
        raise ValueError("unsupported lock")
    entries = spec["sources"]
    if any(
        e["name"].lower() == "uo" or "/uo" in e["ontology"].lower() for e in entries
    ):
        raise ValueError("UO remains review-only")
    bronze.validate_manifest(spec)
    for dep in (ROOT / "experiments/e007/requirements.txt").read_text().splitlines():
        if dep and dep not in (
            "rdflib==" + rdflib.__version__,
            "pyparsing==" + pyparsing.__version__,
        ):
            raise ValueError("dependency lock mismatch")
    rows = silver.compile_module(inputs(store, entries))
    graph = index(rows, entries)
    if not all(graph["coverage"].values()):
        raise ValueError("empty coverage")
    stream = "".join(silver.encode(r) + "\n" for r in rows).encode()
    return dict(
        silver=store.put(stream),
        dependencies=store.save(graph),
        coverage=graph["coverage"],
        views=graph["views"],
        profile=profile(),
    )


def build(store, lock, name, expected):
    if not name.strip() or len(name) > 72 or re.fullmatch("[a-f0-9]{64}", name):
        raise ValueError("invalid name")
    saved = store.one("SELECT * FROM candidates WHERE run=?", store.run)
    if saved:
        prior = verify(store, saved["manifest"])
        return dict(
            name=saved["name"],
            manifest=saved["manifest"],
            views=prior["views"],
            predecessor=prior["predecessor"],
        )
    active = store.active()
    if active["event"] != expected:
        raise ValueError("stale build parent")
    manifest = dict(
        schema=1,
        scope="experimental-silver",
        admitted=False,
        parent=active["active"],
        predecessor=expected,
        lock=lock,
        **compile_full(store, lock),
    )
    key = store.save(manifest)
    with store.transaction():
        if store.current() != expected:
            raise ValueError("parent advanced during build")
        store.db.execute(
            "INSERT OR IGNORE INTO candidates VALUES(?,?,?)", (name, key, store.run)
        )
        row = store.one("SELECT * FROM candidates WHERE manifest=?", key)
        if not row or row["name"] != name:
            raise ValueError("name collision or existing content under another name")
    return dict(name=name, manifest=key, views=manifest["views"], predecessor=expected)


def verify(store, key):
    manifest = store.load(key)
    if manifest["parent"]:
        parent = store.one(
            "SELECT manifest FROM events WHERE seq=?", manifest["predecessor"]
        )
        if not parent or parent[0] != manifest["parent"]:
            raise ValueError("parent event mismatch")
    for field in ("lock", "silver", "dependencies"):
        store.read(manifest[field])
    spec = store.load(manifest["lock"])
    if spec["schema"] == 2:
        from .science.build import verify_extension
        verify_extension(store, manifest, spec)
    elif "science" in manifest:
        raise ValueError("unbound scientific extension")
    for entry in spec["sources"]:
        bronze.verify(entry, store.read(entry["sha256"]))
    return manifest


def replay(store, key):
    m = verify(store, key)
    rebuilt = compile_full(store, m["lock"])
    if m != dict(
        schema=1,
        scope="experimental-silver",
        admitted=False,
        parent=m["parent"],
        predecessor=m["predecessor"],
        lock=m["lock"],
        **rebuilt,
    ):
        raise ValueError("replay mismatch in content or configuration")
    return dict(reproduced=key, silver=m["silver"], scope=m["scope"])


def controls():
    proc = subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=120,
    )
    if (
        proc.returncode
        or not re.search(r"Ran [1-9][0-9]* tests", proc.stderr)
        or "skipped=" in proc.stderr
    ):
        raise ValueError("kernel controls failed: " + proc.stderr[-700:])
    return proc.stderr.strip()


def validate(store, key, expected):
    prior = store.one("SELECT * FROM validations WHERE run=?", store.run)
    if prior:
        if not prior["passed"]:
            raise ValueError("failed validation, start a fresh run")
        return store.load(prior["report"])
    outcome = dict(
        manifest=key, expected=expected, scientific_admission=False, passed=False
    )
    try:
        m = store.load(key)
        active = store.active()
        if (
            m["predecessor"] != expected
            or active["event"] != expected
            or m["parent"] != active["active"]
        ):
            raise ValueError("expected predecessor mismatch")
        outcome.update(replay(store, key))
        if any(v == "unreviewed" for v in m["views"].values()):
            raise ValueError("interpretation lacks an approved control profile")
        outcome["regression"] = controls()
        outcome["passed"] = True
    except Exception as exc:
        outcome["error"] = str(exc)
        raise
    finally:
        report = store.save(outcome)
        with store.transaction():
            store.db.execute(
                "INSERT INTO validations VALUES(?,?,?,?,?,CURRENT_TIMESTAMP)",
                (store.run, key, expected, int(outcome["passed"]), report),
            )
    return outcome


def activate(store, action, key, expected, reason, validation=None):
    with store.transaction():
        receipt = store.one("SELECT * FROM events WHERE run=?", store.run)
        if receipt:
            if (receipt["action"], receipt["manifest"], receipt["predecessor"]) != (
                action,
                key,
                expected,
            ):
                raise ValueError("operation key conflict")
            return dict(receipt)
        if not reason.strip():
            raise ValueError("activation requires a reason")
        if store.current() != expected:
            raise ValueError("stale event, rebuild or review again")
        if store.one("SELECT 1 FROM revoked WHERE manifest=?", key):
            raise ValueError("revoked target")
        m = verify(store, key)
        expected_profile = profile()
        if "science" in m:
            from .science.build import fingerprint
            expected_profile["science"] = fingerprint()
        if m["profile"] != expected_profile:
            raise ValueError("incompatible runtime")
        if action == "rollback":
            row = store.one("SELECT validation FROM events WHERE manifest=?", key)
            if not row or store.active()["active"] == key or not reason.strip():
                raise ValueError(
                    "rollback requires a different historical release and reason"
                )
            validation = row[0]
        elif (
            action != "publish"
            or m["predecessor"] != expected
            or m["parent"] != store.active()["active"]
        ):
            raise ValueError("stale or invalid publication")
        report = store.one(
            "SELECT * FROM validations WHERE run=? AND manifest=? AND passed=1",
            validation,
            key,
        )
        if not report or report["expected"] != m["predecessor"]:
            raise ValueError("matching validation required")
        proof = store.load(report["report"])
        if (
            not proof["passed"]
            or proof["manifest"] != key
            or proof["expected"] != report["expected"]
        ):
            raise ValueError("invalid validation record")
        store.db.execute(
            "INSERT INTO events VALUES(NULL,?,?,?,?,?,?,CURRENT_TIMESTAMP)",
            (store.run, action, key, expected, validation, reason),
        )
        return dict(store.one("SELECT * FROM events WHERE run=?", store.run))


def impact(store, key, seeds=None):
    manifest = verify(store, key)
    indexes = [store.load(manifest["dependencies"])]
    if manifest["parent"]:
        indexes.append(store.load(verify(store, manifest["parent"])["dependencies"]))
    reverse = defaultdict(set)
    for graph in indexes:
        for k, v in graph["reverse"].items():
            reverse[k].update(v)
    roots = set(seeds or set().union(*(g["coverage"] for g in indexes)))
    affected = set(roots)
    queue = list(roots)
    while queue:
        for node in reverse[queue.pop()] - affected:
            affected.add(node)
            queue.append(node)
    routes = {r["id"]: r for g in indexes for r in g["routes"]}
    goals = {r["conclusion"] for r in routes.values() if r["id"] in affected}
    return dict(
        unknown_seeds=sorted(roots - set(reverse) - set(routes) - goals),
        roots=sorted(roots),
        affected=sorted(affected),
        alternatives=[
            routes[k] for k in sorted(routes) if routes[k]["conclusion"] in goals
        ],
        full_rebuild=True,
        reason="New bindings, opposition and undeclared common origins require full review.",
    )
