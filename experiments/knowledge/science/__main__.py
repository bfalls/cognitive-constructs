"""Prepare scientific locks using the local lifecycle, or read an activated view."""

import argparse
import json
from pathlib import Path

from experiments.e007 import bronze

from .. import sources
from ..registry import Registry


def prepare(store, release, cache, prior, online):
    from .acquire import PINS, acquire

    (entry,) = [e for e in PINS if e["release"] == release]
    entries = bronze.manifest()
    for desc in entries:
        key = desc["sha256"]
        if not store.path(key).exists():
            data = (Path(prior) / "objects" / key).read_bytes()
            bronze.verify(desc, data)
            store.put(data)
    core = sources.acquire_closure(store, entries)["lock"]
    catalog = acquire(store, Path(cache), Path(prior), online)
    spec = dict(store.load(core), schema=2, core=core, catalog=catalog, unit_view=entry)
    return dict(
        lock=store.save(spec), release=release, experimental=True, scope=entry["scope"]
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", required=True, type=Path)
    sub = p.add_subparsers(dest="action", required=True)
    pin = sub.add_parser("prepare")
    pin.add_argument("release")
    pin.add_argument("--cache", required=True)
    pin.add_argument("--prior", required=True)
    pin.add_argument("--online", action="store_true")
    sub.add_parser("audit")
    read = sub.add_parser("convert")
    read.add_argument("kind")
    read.add_argument("source")
    read.add_argument("target")
    read.add_argument("value")
    read.add_argument("--event", type=int)
    read.add_argument("--brief", action="store_true")
    args = vars(p.parse_args())
    root = args.pop("root")
    action = args.pop("action")
    if action != "prepare" and not (root / "history.sqlite").is_file():
        p.error("missing local registry")
    store = Registry(root)
    if action == "audit":
        from src.scientific import ScientificView

        from .controls import audit, exercise

        result = audit(store)
        result["controls"] = exercise(ScientificView(store), True)
    elif action == "prepare":
        result = store.execute(args, prepare)
    else:
        from src.scientific import ScientificView

        event = args.pop("event")
        brief = args.pop("brief")
        view = ScientificView(store, event)
        result = view.ask(args["kind"], args["source"], args["target"], args["value"])
        if brief:
            result.pop("evidence", None)
    print(json.dumps(result, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
