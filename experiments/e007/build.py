"""Run from the repository root. Network acquisition requires --fetch."""
import argparse
from collections import Counter
from pathlib import Path
import resource
import sys
from time import perf_counter

from .bridge import admit, explanation, subclass
from .bronze import acquire, digest, manifest, DEFAULT
from .silver import compile_module, publish, summarize


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--manifest", type=Path, default=DEFAULT)
    parser.add_argument("--cache", type=Path, default=Path(".e007/bronze"))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--admit", help="explicit module name for the classification trial")
    parser.add_argument("--transitive", action="store_true")
    parser.add_argument("--why", nargs=2, metavar=("CHILD_IRI", "PARENT_IRI"),
                        help="inspect a single scoped subclass judgment")
    args = parser.parse_args()
    if (args.why or args.transitive) and not args.admit:
        parser.error("--transitive requires --admit")
    start = perf_counter()
    inputs = acquire(args.cache, manifest(args.manifest), args.fetch)
    for entry, data in inputs:
        print(entry["name"], len(data), digest(data))
    compiled = perf_counter()
    rows = compile_module(inputs)
    summarize(rows)
    for field in ("same_signature", "same_labels"):
        print(field, [r["entity"].split("/")[-1] for r in rows
                      if r["kind"] == "comparison" and not r[field]])
    for role in ("class", "relation", "subclass"):
        counts = Counter(r.get("assertion", r["subject"]) for r in rows if r.get("role") == role)
        print(role, len(counts), "shared", sum(n > 1 for n in counts.values()))
    args.out.parent.mkdir(exist_ok=True, parents=True)
    publish(rows, args.out)
    print("Silver", digest(args.out.read_bytes()), len(rows), "rows", perf_counter()-compiled, "s")
    if args.admit:
        release, = [e["sha256"] for e, _ in inputs if e["name"] == args.admit]
        view = admit(rows, {release}, transitive=args.transitive)
        revision = view.history()[-1]
        trace = revision.trace
        grounded = sum(bool(explanation(trace, goal)) for goal in trace.warrants)
        print("reports, rules, warranted, grounded, inspections, work",
              len(revision.records), len(revision.policy.rules), len(trace.warrants),
              grounded, trace.inspections, trace.work)
        if args.why:
            answer = view.evaluate(subclass(*args.why))
            print("judgment", answer.judgment, "release", release)
            if answer.judgment == "A":
                for goal, route in explanation(trace, answer.query).items():
                    if isinstance(route, tuple):
                        print(goal, "evidence", route)
                    else:
                        print(goal, "rule", route.id, "from", route.premises)
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print("wall seconds", perf_counter()-start, "peak MiB",
          rss / (1048576 if sys.platform == "darwin" else 1024))


if __name__ == "__main__":
    main()
