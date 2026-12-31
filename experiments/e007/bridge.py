"""Finite review view of Silver. All domain decisions are explicit caller inputs."""
from src.kernel import Claim, Concept, Evidence, Kernel, Policy, Rule, Source

from .silver import identity


def subclass(child, parent):
    # Use one predicate per parent to keep both arguments stable IRI strings.
    return Claim("subclass:" + parent, child)


def ground(edges):
    """Find possible bindings only. The kernel must warrant both premises."""
    reach = {}
    for child, parent in edges:
        reach.setdefault(child, set()).add(parent)
    for via in sorted(reach):
        for child in reach:
            if via in reach[child]:
                reach[child].update(reach[via])
    for x in sorted(reach):
        for y in sorted(reach[x]):
            for z in sorted(reach.get(y, ())):
                if y not in (x, z):
                    yield Rule(identity("subclass-transitivity-v1", x, y, z),
                               (subclass(x, y), subclass(y, z)), subclass(x, z))


def admit(rows, releases, *, transitive):
    """Caller explicitly licenses scoped publisher testimony in this view."""
    if len(releases) != 1:
        raise ValueError("one interpretation per trial")
    selected = {r["id"]: r["manifest"] for r in rows
                if r["kind"] == "release" and r["id"] in releases}
    if not selected or selected.keys() != set(releases):
        raise ValueError("unknown release")
    triples = [t for t in rows if t.get("release") in selected]
    classes = tuple(sorted({t["subject"] for t in triples if t["role"] == "class"}))
    if not 0 < len(classes) <= 120:
        raise ValueError("outside bounded fragment")
    concepts = tuple(Concept("subclass:" + parent, classes) for parent in classes)
    permits = tuple(c.id for c in concepts)
    sources = tuple(Source(key, selected[key]["ontology"], permits) for key in sorted(selected))
    edges = set()
    batch = []
    for t in sorted(triples, key=lambda t: t["id"]):
        if t["status"] == "supported" and t["role"] == "subclass":
            pair = t["subject"], t["object"]
            edges.add(pair)
            batch.append(Evidence(t["id"], t["release"], subclass(*pair), t["assertion"]))
    rules = tuple(ground(edges)) if transitive else ()
    kernel = Kernel(Policy(concepts, sources, rules))
    kernel.revise("steward", 0, "scoped classification trial", batch)
    return kernel


def explanation(trace, goal):
    """Give a finite first-entry witness, retaining release-local triple IDs."""
    result = {}
    def visit(atom):
        if atom in result:
            return
        for path in trace.warrants[atom]:
            if path.evidence:
                result[atom] = path.evidence
                return
            if all(trace.depth[x] < trace.depth[atom] for x in path.rule.premises):
                result[atom] = path.rule
                for x in path.rule.premises:
                    visit(x)
                return
        raise ValueError("missing grounded route")
    visit(goal)
    return result
