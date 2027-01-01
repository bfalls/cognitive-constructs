"""Local research CLI. JSON on stdout, diagnostics on stderr."""

import argparse
import json
from pathlib import Path
import sys
from uuid import uuid4

from . import baseline, comparison, sources
from .registry import Registry


def parser():
    p = argparse.ArgumentParser(
        prog="python -m experiments.knowledge",
        description="Operate isolated experimental Silver baselines.",
    )
    p.add_argument("--root", default=".e007/knowledge", help="local research registry")
    p.add_argument("--run-id", help="stable idempotency key for a request")
    sub = p.add_subparsers(dest="action", required=True)
    for name, desc in [
        ("sources", "Show configured GitHub repositories and paths"),
        ("discover", "Scan official releases without activating them"),
    ]:
        item = sub.add_parser(name, help=desc)
        item.add_argument("--config", default=str(sources.DEFAULT))
        if name == "discover":
            choice = item.add_mutually_exclusive_group(required=True)
            choice.add_argument("--all", action="store_true")
            choice.add_argument("--source")
    for name, desc in [
        ("releases", "View cached history and day intervals"),
        ("acquire", "Pin one complete file from a discovered tag"),
        ("diff", "Compare two acquired tags under one variant"),
    ]:
        item = sub.add_parser(name, help=desc)
        item.add_argument("source")
        if name != "releases":
            item.add_argument("--variant", help="explicit registry path alias")
        if name == "acquire":
            item.add_argument("--release", required=True)
            item.add_argument(
                "--sha256", help="expected digest from independent review"
            )
        if name == "diff":
            item.add_argument("old")
            item.add_argument("new")
    review = sub.add_parser(
        "historical", help="Replay an E-008 UO base pin without discovery"
    )
    review.add_argument("tag")
    review.add_argument(
        "--fetch", action="store_true", help="download missing verified bytes"
    )
    variants = sub.add_parser(
        "variants", help="Check configured files against a release tree"
    )
    variants.add_argument("source")
    variants.add_argument("tag")
    group = sub.add_parser(
        "lock", help="Resolve selected RDF/XML pins and check all imports"
    )
    group.add_argument("pins", nargs="+")
    v = sub.add_parser(
        "verify", help="Import and check a schema 1 lock or an acquired pin"
    )
    choice = v.add_mutually_exclusive_group(required=True)
    choice.add_argument("--manifest")
    choice.add_argument("--pin")
    v.add_argument("--fetch", action="store_true")
    v.add_argument("--cache", help="optional E-007 Bronze directory")
    b = sub.add_parser("build", help="Compile an offline full experimental baseline")
    b.add_argument("--lock", required=True, help="verified lock SHA-256")
    b.add_argument("--name", required=True)
    b.add_argument("--full", action="store_true", required=True)
    b.add_argument(
        "--expect", type=int, required=True, help="current event number, 0 for genesis"
    )
    for name, desc in [
        ("inspect", "Display baseline metadata"),
        ("impact", "Trace reverse dependencies"),
        ("replay", "Verify and rebuild offline"),
        ("validate", "Replay and test candidate"),
        ("publish", "Explicitly activate a validated experimental baseline"),
        ("rollback", "Reactivate an eligible historical baseline"),
        ("revoke", "Block a defective manifest"),
    ]:
        item = sub.add_parser(name, help=desc)
        item.add_argument("baseline")
        if name in ("validate", "publish", "rollback"):
            item.add_argument("--expect", type=int, required=True)
        if name in ("publish", "rollback", "revoke"):
            item.add_argument("--reason", required=True)
        if name == "publish":
            item.add_argument(
                "--validation", required=True, help="successful validation run ID"
            )
        if name == "impact":
            item.add_argument("--seed", action="append")
    for name, desc in [
        ("resume", "Retry a recorded operation"),
        ("cleanup", "Clear inactive staging files"),
        ("show", "Display a verified JSON object"),
    ]:
        sub.add_parser(name, help=desc).add_argument("identifier")
    restore = sub.add_parser(
        "restore", help="Repair a missing or corrupt digest from backup"
    )
    restore.add_argument("digest")
    restore.add_argument("--file", required=True)
    sub.add_parser("status", help="Active event, candidates and unfinished operations")
    sub.add_parser(
        "history", help="Runs, attempts, validations and publication history"
    )
    return p


def perform(store, action, **args):
    if action == "restore":
        return store.restore(args["digest"], args["file"])
    if action == "discover":
        return {
            name: sources.discover(store, name, cfg)
            for name, cfg in args["configs"].items()
        }
    if action == "historical":
        return sources.historical(store, args["tag"], args["fetch"])
    if action == "variants":
        return sources.variants(store, args["source"], args["tag"])
    if action == "lock":
        return sources.combine(store, args["pins"])
    if action == "verify":
        if args["pin"]:
            return sources.verify_release(store, store.load(args["pin"]))
        return sources.verify_lock(
            store, args["manifest"], args["fetch"], args["cache"], args["expected_lock"]
        )
    if action == "acquire":
        return sources.acquire_release(
            store,
            args["source"],
            args["release"],
            args["variant"],
            args["sha256"],
            args["revision"],
        )
    if action == "diff":
        return comparison.diff(store, **args)
    if action == "build":
        return baseline.build(store, args["lock"], args["name"], args["expect"])
    key = store.resolve(args["baseline"])
    if action == "impact":
        return baseline.impact(store, key, args["seed"])
    if action == "replay":
        return baseline.replay(store, key)
    if action == "validate":
        return baseline.validate(store, key, args["expect"])
    if action in ("publish", "rollback"):
        return baseline.activate(
            store, action, key, args["expect"], args["reason"], args.get("validation")
        )
    if action == "revoke":
        with store.transaction():
            if not args["reason"].strip():
                raise ValueError("reason required")
            store.db.execute(
                "INSERT OR IGNORE INTO revoked(manifest,reason,run) VALUES(?,?,?)",
                (key, args["reason"], store.run),
            )
        return dict(revoked=key)
    raise ValueError("unknown operation")


def dispatch(store, request, token):
    action = request["action"]
    if action in ("sources", "discover"):
        config = json.loads(Path(request.pop("config")).read_text())
        if action == "sources":
            return config
        names = sorted(config) if request.pop("all") else [request["source"]]
        request = dict(action=action, configs={k: config[k] for k in names})
    if action == "releases":
        return sources.releases(store, request["source"])
    if action in ("diff", "acquire") and not request["variant"]:
        request["variant"] = sources.latest(store, request["source"])["config"][
            "default"
        ]
    if action == "acquire":
        request["revision"] = sources.selected_commit(
            store, request["source"], request["release"], request["variant"]
        )
    if action == "verify" and request["manifest"]:
        request["manifest"] = str(Path(request["manifest"]).resolve())
        request["expected_lock"] = sources.bronze.digest(
            Path(request["manifest"]).read_bytes()
        )
    if action == "status":
        return dict(
            **store.active(),
            candidates=store.rows("SELECT * FROM candidates"),
            unfinished=store.rows(
                "SELECT id,state,result FROM runs WHERE state!='done'"
            ),
        )
    if action == "history":
        return {
            table: store.rows("SELECT * FROM " + table + " ORDER BY rowid")
            for table in (
                "events",
                "validations",
                "revoked",
                "runs",
                "attempts",
                "discoveries",
                "pins",
            )
        }
    if action == "inspect":
        key = store.resolve(request["baseline"])
        return dict(
            manifest=key,
            contents=baseline.verify(store, key),
            revocations=store.rows("SELECT * FROM revoked WHERE manifest=?", key),
        )
    if action == "show":
        return store.load(request["identifier"])
    if action == "cleanup":
        return store.cleanup(request["identifier"])
    if action == "resume":
        return store.execute(None, perform, request["identifier"])
    return store.execute(request, perform, token)


def main(argv=None):
    args = vars(parser().parse_args(argv))
    token = args.pop("run_id") or uuid4().hex
    try:
        store = Registry(args.pop("root"))
        try:
            result = dispatch(store, args, token)
            print(json.dumps(result, sort_keys=True, indent=2, ensure_ascii=False))
        finally:
            store.db.close()
        return 0
    except Exception as exc:
        print(
            json.dumps(
                dict(
                    error=str(exc),
                    type=type(exc).__name__,
                    request=args.get("identifier", token),
                )
            ),
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    sys.exit(main())
