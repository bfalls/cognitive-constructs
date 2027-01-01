"""Science extension to the full reference builder. One lock, event and replay."""

from experiments.e007 import bronze

from .acquire import HERE, LOCK, graphs, verify


ROOT = HERE.parents[2]


def fingerprint():
    # Only interpretation, persistence and reasoning inputs belong to this ABI.
    # A registry replay driver or a test report cannot change a mapping.
    files = [
        HERE / name
        for name in (
            "build.py",
            "acquire.py",
            "adapters.py",
            "rules.py",
            "policy.json",
            "pins.json",
        )
    ]
    files += [
        ROOT / name
        for name in (
            "src/quantities.py",
            "src/restrictions.py",
            "src/scientific.py",
            "experiments/e009/module.py",
            "experiments/e009/module.json",
            "experiments/e010/readings.json",
            "experiments/knowledge/uo-review.json",
        )
    ]
    return {
        str(p.relative_to(ROOT)): bronze.digest(p.read_bytes()) for p in sorted(files)
    }


def extend(store, spec, compile_core):
    if set(spec) != {"schema", "core", "sources", "catalog", "unit_view"}:
        raise ValueError("unknown scientific extension fields")
    verify(store, spec)
    core = store.load(spec["core"])
    if (
        core != dict(schema=1, sources=bronze.manifest())
        or spec["sources"] != core["sources"]
    ):
        raise ValueError("requires original independent core releases")
    product = compile_core(store, spec["core"])
    product["profile"]["science"] = fingerprint()
    graph = store.load(product["dependencies"])
    from .adapters import compile_science

    data = compile_science(
        store, spec["unit_view"], graphs(store), product["profile"]["science"]
    )
    # A mapped judgment binds its rule and the complete version of each actual input.
    # Changing a historical UO release must leave unrelated SI judgments reusable.
    data.update(catalog=spec["catalog"], policy=product["profile"]["science"])
    data["standards"] = {k: LOCK[k] for k in data["authority"]["sources"]}
    data["admission"] = "local-research-only"
    data["totals"] = dict(
        triples=sum(v["triples"] for v in data["coverage"].values() if "triples" in v),
        distinct_subjects=len(data["concepts"]),
        judgments=len(data["judgments"]),
    )
    graph["reverse"].setdefault(spec["catalog"], []).extend(
        [entry["sha256"] for entry in LOCK.values()]
    )
    key = product["science"] = store.save(data)
    for name, stats in data["coverage"].items():
        product["coverage"][name] = stats
    # Existing impact traversal accepts SHA-256 sources and scoped interpretation IDs.
    deps = graph["reverse"]
    for record in data["judgments"]:
        for input_id in record["dependencies"]:
            deps.setdefault(input_id, []).append(record["id"])
    graph["reverse"] = {k: sorted(set(v)) for k, v in deps.items()}
    graph["coverage"] = product["coverage"]
    graph["science"] = key
    product["dependencies"] = store.save(graph)
    return product


def verify_extension(store, manifest, spec):
    if set(spec) != {"schema", "core", "sources", "catalog", "unit_view"}:
        raise ValueError("unknown scientific extension fields")
    verify(store, spec)
    if store.load(spec["core"]) != dict(schema=1, sources=spec["sources"]):
        raise ValueError("core mismatch")
    key = manifest["science"]
    data = store.load(key)
    if (
        data["catalog"] != spec["catalog"]
        or data["view"] != spec["unit_view"]["sha256"]
        or data["policy"] != manifest["profile"]["science"]
        or store.load(manifest["dependencies"])["science"] != key
    ):
        raise ValueError("unbound judgment")
    for source in data["sources"].values():
        if "statements" in source:
            store.read(source["statements"])
