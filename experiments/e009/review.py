"""Offline E-009 controls. Emit reproducible local ledgers without changing any registry."""

import argparse
from itertools import product
from pathlib import Path

from rdflib import Graph, URIRef
from rdflib.namespace import OWL, RDF, RDFS

from experiments.e007 import bridge, silver
from src.kernel import Audit, Claim

from .module import EDGES, HOLDOUT, PINS, PLAN, TERMS, Module, Reference, source

LENGTH = ("family", "length")
DERIVED = {
    (term, parent) for term in ("metre", "centimetre") for parent in ("length", "unit")
}
EXPECTED = EDGES | DERIVED | {("family", "unit")}
SURVIVORS = EDGES - {LENGTH}
DEFINITION = URIRef(silver.OBO + "IAO_0000115")
REPLACEMENT = URIRef(silver.OBO + "IAO_0100001")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def boundary_controls(module):
    rejected = []
    for name in PLAN["individuals"]:
        for position in ("child", "parent"):
            individual = module.ref(name, "individual")
            pair = (
                (individual, module.ref("length"))
                if position == "child"
                else (module.ref("length"), individual)
            )
            try:
                module.claim(*pair)
            except ValueError:
                rejected.append([name, position])
            else:
                raise ValueError("individual bound as class")
    for target in (
        "UO_0000002",
        "BFO_0000040",
        "BFO_0000015",
        "UO_0010048",
        "UO_0000039",
        "measurement-bearer",
        "measurement-event",
    ):
        try:
            module.claim(
                module.ref("metre"),
                Reference(module.release, URIRef(silver.OBO + target), "class"),
            )
        except ValueError:
            rejected.append(target)
        else:
            raise ValueError("external admission")
    return rejected


def check_view(module, view, accepted, tick=None):
    """Independent finite oracle, including all reverse and reflexive queries."""
    for pair in product(TERMS, repeat=2):
        actual = view.evaluate(module.query(*pair), tick).judgment
        expected = "A" if pair in accepted else "U"
        require(actual == expected, f"{pair} expected {expected}, got {actual}")
    return dict(accepted=len(accepted), unknown=len(TERMS) ** 2 - len(accepted))


def witness(module, view, pair):
    trace = view.history()[-1].trace
    goal = module.query(*pair)
    routes = bridge.explanation(trace, goal)
    names = {module.ref(term).id: term for term in TERMS}

    def label(claim):
        return [names[claim.subject], names[claim.predicate.removeprefix("subclass:")]]

    def expand(node):
        route = routes[node]
        if isinstance(route, tuple):
            require(
                list(route) == [module.edges[tuple(label(node))]], "unmatched assertion"
            )
            return dict(edge=label(node), source=route[0])
        require(
            route.head == node and len(route.premises) == 2, "incorrect rule instance"
        )
        left, right = map(label, route.premises)
        require(
            left[1] == right[0] and [left[0], right[1]] == label(node),
            "invalid transitive step",
        )
        instance = silver.identity("E-009 rule", module.release, route.id)
        return dict(
            edge=label(node),
            rule=route.id,
            instance=instance,
            premises=[expand(x) for x in route.premises],
        )

    return expand(goal)


def historical_checks(graph):
    """Read-only sentinels from E-008, excluded even when used in anonymous contexts."""

    def iri(code):
        return URIRef(silver.OBO + "UO_" + code)

    obsolete = iri("0010048")
    definitions = {}
    for code in ("0000297", "0000298", "0010009", "0000326"):
        (text,) = graph.objects(iri(code), DEFINITION)
        definitions[code] = silver.identity("definition", text.n3())
    return dict(
        definitions=definitions,
        deprecated=any(
            v.toPython() is True for v in graph.objects(obsolete, OWL.deprecated)
        ),
        named=(obsolete, RDF.type, OWL.NamedIndividual) in graph,
        replacement=sorted(str(x) for x in graph.objects(obsolete, REPLACEMENT)),
        old_parent=(obsolete, RDFS.subClassOf, iri("0000006")) in graph,
        enumerated=any(
            list(graph.objects(b, OWL.oneOf))
            for b in graph.objects(obsolete, OWL.equivalentClass)
        ),
        collision=bool(
            set(graph.objects(iri("0010009"), RDFS.label))
            & set(graph.objects(iri("0000297"), RDFS.label))
        ),
    )


def run_view(module, graph):
    refused = boundary_controls(module)
    original = module.view(separated=False)
    baseline = {}
    admitted = {
        row["subject"]
        for row in module.rows(separated=False)
        if row.get("role") == "class"
    }
    for child in PLAN["individuals"]:
        for parent in ("length", "unit"):
            claim = bridge.subclass(str(TERMS[child]), str(TERMS[parent]))
            require(str(TERMS[child]) not in admitted, "unexpected active class")
            try:
                original.evaluate(claim)
            except ValueError:
                baseline[child + "-" + parent] = "outside domain"
            else:
                raise ValueError("baseline unexpectedly admitted mixed-role query")
    require(
        original.evaluate(
            bridge.subclass(str(TERMS["family"]), str(TERMS["unit"]))
        ).judgment
        == "A",
        "baseline control lost",
    )
    direct = check_view(module, module.view(transitive=False), EDGES)
    trial = module.view()
    # A bare unit identifier cannot authorize arithmetic, measurement or participation.
    for predicate in (
        "convert:centimetre",
        "convert:metre",
        "measures",
        "participates-in",
    ):
        try:
            trial.evaluate(Claim(predicate, module.ref("metre").id))
        except ValueError:
            refused.append(predicate)
        else:
            raise ValueError("unsupported predicate entered the review policy")
    check_view(module, trial, EXPECTED)
    control = check_view(module, module.view(include_control=True), EXPECTED | HOLDOUT)
    # A copied annotation is additional testimony about wording, never a second edge.
    copied = Graph()
    copied += graph
    before = len(copied)
    (original_text,) = graph.objects(TERMS["metre"], DEFINITION)
    copied.add((TERMS["centimetre"], DEFINITION, original_text))
    require(len(copied) > before, "copy did not change input")
    scratch = Module(module.entry, copied, fixture=True)

    def rule_inputs(view):
        keys = {view.ref(name).id: name for name in TERMS}
        return sorted(
            (keys[row["subject"]], keys[row["object"]])
            for row in view.rows(separated=True)
            if row.get("role") == "subclass"
        )

    require(
        rule_inputs(scratch) == rule_inputs(module) == sorted(EDGES),
        "copy added support",
    )
    scratch_view = scratch.view()
    check_view(scratch, scratch_view, EXPECTED)
    require(
        len(scratch_view.history()[-1].records) == len(trial.history()[-1].records),
        "additional report from copied definition",
    )
    proofs = [witness(module, trial, p) for p in sorted(EXPECTED)]
    target = module.edges[LENGTH]
    trial.revise(
        "checker",
        1,
        "synthetic withdrawal of the family link",
        (Audit("remove-parent", target, "scope control"),),
    )
    after = check_view(module, trial, SURVIVORS)
    check_view(module, module.view(omit={LENGTH}), SURVIVORS)
    before = check_view(module, trial, EXPECTED, 1)

    def leaves(proof):
        if "source" in proof:
            return [proof["source"]]
        return [
            source_id for premise in proof["premises"] for source_id in leaves(premise)
        ]

    for proof in proofs:
        if tuple(proof["edge"]) in DERIVED:
            require(target in leaves(proof), "missing shared dependency")
    return dict(
        baseline=baseline,
        direct=direct,
        transitive=before,
        withdrawn=after,
        control=control,
        refused=refused,
        witnesses=proofs,
        history=historical_checks(graph),
    )


def run(root):
    reports = []
    for entry in PINS:
        graph = source(entry, (Path(root) / "objects" / entry["sha256"]).read_bytes())
        module = Module(entry, graph)
        reports.append(
            dict(inventory=module.inventory(), results=run_view(module, graph))
        )
    return dict(plan=silver.identity("E-009", PLAN), views=reports)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    report = run(args.root)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x", encoding="utf-8") as stream:
        stream.write(silver.encode(report) + "\n")
    for view in report["views"]:
        print(
            view["inventory"]["release"],
            view["inventory"]["disposition"],
            view["results"]["transitive"],
            view["results"]["withdrawn"],
        )
