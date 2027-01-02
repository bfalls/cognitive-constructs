"""Recompile, replay or inspect a measurement projection. Reports stay in private memory."""

import argparse
import json
import sys
from pathlib import Path

from src.scientific import ScientificView

from ..registry import Registry
from .catalog import derive, open_catalog, verify
from .service import connect, dispatch


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base", required=True, type=Path)
    p.add_argument("--root", required=True, type=Path)
    p.add_argument("--event", type=int, help="explicit authorized historical scope")
    actions = p.add_subparsers(dest="action", required=True)
    compile_cmd = actions.add_parser("compile")
    compile_cmd.add_argument("--cache", type=Path, required=True)
    compile_cmd.add_argument("--online", action="store_true")
    for op in ("replay", "explain", "evaluate"):
        parser = actions.add_parser(op)
        parser.add_argument("receipt")
        if op == "explain":
            parser.add_argument("name", nargs="?")
    args = p.parse_args()
    if (
        not (args.base / "history.sqlite").is_file()
        or args.base.resolve() == args.root.resolve()
    ):
        p.error("select a verified parent and a distinct private metrology registry")
    if args.action != "compile" and not (args.root / "history.sqlite").is_file():
        p.error("missing metrology store")
    base, child = Registry(args.base), Registry(args.root)
    if args.action == "compile":
        result = derive(child, base, args.cache, args.online, args.event)
    elif args.action == "evaluate":
        service = connect(child, base, args.receipt, args.event)
        data = json.load(sys.stdin)
        result = dispatch(service, data)
    else:
        view = ScientificView(base, args.event)
        key, doc = open_catalog(child, view, args.receipt)
        if args.action == "replay":
            verify(child, view, key, replay=True)
            result = dict(reproduced=key, parent=view.key)
        elif args.name:
            result = dict(
                silver=key,
                parent=view.key,
                term=doc["claims"].get(args.name),
                rule=doc["rules"].get(args.name),
                relations=[
                    r for r in doc["links"] if args.name in (r["subject"], r["target"])
                ],
            )
        else:
            result = dict(
                silver=key,
                parent=doc["parent"],
                operations=sorted(doc["rules"]),
                concepts=sorted(doc["claims"]),
                deferred=doc["deferred"],
            )
    print(json.dumps(result, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
