"""Closed evaluation profile over normalized records. No graph traversal at query time."""

from collections import defaultdict
from fractions import Fraction

from experiments.e007.silver import identity


def tail(term):
    return term.rsplit("/", 1)[-1]


def glyph(symbol):
    return symbol.replace("µ", "μ")


def fraction(value):
    if value is None:
        return None
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError):
        return None


def evaluate(records, si, definition, policy):
    judgments = []
    roles = defaultdict(list)
    version = identity("rules", policy)
    all_claims = {node: identity("record", node, r) for node, r in records.items()}
    for iri, row in records.items():
        roles[row["role"]].append(iri)

    def decide(node, kind, state, reason, grounds, **values):
        grounds = [
            *grounds,
            version,
            *[all_claims[x] for x in grounds if x in all_claims],
        ]
        deps = sorted(set(grounds))
        row = dict(
            subject=node,
            kind=kind,
            mapping_version=version,
            status=state,
            eligible=state == "accepted",
            reason=reason,
            dependencies=deps,
            rule=policy["version"],
            **values,
        )
        row["id"] = identity("scientific-assertion", row)
        judgments.append(row)
        return row

    # Concept and kind associations are scoped relationships, never string guesses.
    prefixes = {}
    for iri in roles["prefix"]:
        claim = records[iri]
        name = tail(claim["match"] or "")
        pin = si["prefixes"].get(name)
        scale = fraction(claim["factor"])
        if (
            not (
                pin
                and claim["decimal"]
                and (claim["match"] or "").startswith(policy["prefix_namespace"])
            )
            or claim["deprecated"]
            or claim["multiple"]
            or not claim["symbol"]
        ):
            continue
        if scale == fraction(pin["factor"]) and glyph(claim["symbol"] or "") == glyph(
            pin["symbol"]
        ):
            prefixes[iri] = (name, pin)

    units = roles["unit"]
    for key, base in sorted(si["bases"].items()):
        (k,) = [x for x in roles["kind"] if tail(x) == key]
        vector = records[k]["vector"]
        if (
            not vector
            or tail(vector) != base["vector"]
            or vector not in roles["dimension"]
        ):
            raise ValueError("unresolved base vector: " + key)

        axes = records[vector]["axes"]
        if len(axes) != 7 or any(
            fraction(v) != int(axis == key) for axis, v in axes.items()
        ):
            raise ValueError("unverified dimension exponents")

        def eq(u):
            item = records[u]
            return k in item["kinds"] and item["vector"] == vector

        anchors = [
            u
            for u in units
            if eq(u)
            and records[u]["symbol"] == base["symbol"]
            and (records[u]["match"] or "").startswith(policy["unit_namespace"])
            and tail(records[u]["match"] or "") == base["name"]
        ]
        if len(anchors) != 1:
            raise ValueError("non-unique reference: " + key)
        root = anchors[0]
        roots = {root: Fraction(1)}
        label, prefixname, unprefixed, symbol = policy["mass_root"]
        if label == base["label"]:
            prefix = si["prefixes"][prefixname]
            if (
                base["name"] != prefixname + unprefixed
                or base["symbol"] != prefix["symbol"] + symbol
            ):
                raise ValueError("reference decomposition")
            (parent,) = [
                u
                for u in units
                if eq(u)
                and records[u]["parent"] == root
                and records[u]["symbol"] == symbol
                and not records[u]["prefix"]
            ]
            roots[parent] = Fraction(1) / Fraction(prefix["factor"])

        def decide_unit(node, reference_scale=None):
            item = records[node]
            deps = [item["source"], k, vector, root, si["sources"]["base"], node]
            prefix = item["prefix"]
            parent = item["parent"]
            basis = dict(
                reference=root,
                dimension=vector,
                offset=item["offset"],
                offset_policy="linear only",
                publisher_factor=item["factor"],
            )

            def finish(status, reason, **values):
                return decide(node, k, status, reason, deps, **basis, **values)

            if not node.startswith(policy["unit_catalog"]):
                return finish("quarantined", "untrusted scientific identity")
            if (
                item["deprecated"]
                or records[k]["deprecated"]
                or records[vector]["deprecated"]
            ):
                return finish("quarantined", "deprecated dependency")
            if item["multiple"]:
                return finish("conflicting", "nonunique scale or role field")
            if item["vector"] != vector:
                return finish(
                    "conflicting" if item["vector"] else "unknown",
                    "incompatible or absent dimension",
                )
            if not item["symbol"]:
                return finish("unknown", "no unambiguous symbol")
            if (
                any(
                    token.lower() in flag.lower()
                    for token in (
                        "logarithm",
                        "offset",
                        "expression",
                        "factorunit",
                        "conversionfunction",
                    )
                    for flag in item["flags"]
                )
                or item["offset"] is not None
            ):
                return finish("deferred", "offset or unsupported expression")
            if reference_scale is not None:
                expected = reference_scale
                if node != root:
                    if item["parent"] != root or prefix is not None:
                        return finish("conflicting", "inconsistent reference chain")
                    if not roots_reviewed[root]["eligible"]:
                        return finish("unknown", "suspended reference")
                    deps.extend([si["sources"]["si"], roots_reviewed[root]["id"]])
                elif parent or prefix:
                    return finish("conflicting", "ambiguous reference")
            else:
                if prefix not in prefixes or parent not in roots_reviewed:
                    return finish("deferred", "no licensed decimal path")
                link = roots_reviewed[parent]
                name, authority = prefixes[prefix]
                deps.extend([prefix, parent, link["id"], si["sources"]["si"]])
                if not link["eligible"]:
                    return finish("unknown", "unavailable reference")
                expected = Fraction(authority["factor"]) * Fraction(link["scale"])
                basis.update(prefix=prefix, rule_input=authority["row"], parent=parent)
                symbol = authority["symbol"] + records[parent]["symbol"]
                if glyph(item["symbol"] or "") != glyph(symbol):
                    return finish("conflicting", "symbol disagrees with composition")
                bridge = policy["correspondence"]
                if (base["label"], name, base["name"]) == (
                    bridge["kind"],
                    bridge["prefix"],
                    bridge["base"],
                ):
                    deps.extend(
                        [
                            definition["source"],
                            definition["method"],
                            definition["prefix"],
                            definition["unit"],
                            identity(
                                "external claim",
                                definition["prefix"],
                                definition["literal"],
                            ),
                        ]
                    )
                    if (
                        definition["matrix"].get(bridge["class"] + ">" + bridge["kind"])
                        != "A"
                    ):
                        return finish("unknown", "missing role warrant")
                    if (
                        definition["paths"] != sorted(bridge["paths"])
                        or not definition["reading"]
                    ):
                        return finish("unknown", "missing external evidence")
                    if Fraction(definition["reading"]) != Fraction(authority["factor"]):
                        return finish(
                            "conflicting", "external definition contradicts SI"
                        )
            if item.get("scientific") and fraction(item["scientific"]) != expected:
                return finish("conflicting", "alternative multiplier disagrees")
            proposed = fraction(item["factor"])
            if proposed is None:
                return finish("unknown", "no readable multiplier")
            if proposed <= 0 or proposed != expected:
                return finish("conflicting", "reported multiplier disagrees with SI")
            return finish(
                "accepted", "exact reference and vector verified", scale=str(expected)
            )

        roots_reviewed = {}
        for iri, value in roots.items():
            roots_reviewed[iri] = decide_unit(iri, value)
        for node in units:
            if node not in roots and k in records[node]["kinds"]:
                decide_unit(node)

    considered = {j["subject"] for j in judgments}
    for node in units:
        if node not in considered:
            r = records[node]
            reason = (
                "unsupported expression" if r["flags"] else "outside selected kinds"
            )
            decide(
                node,
                None,
                "quarantined" if r["deprecated"] else "deferred",
                reason,
                [node, r["source"]],
            )
    return sorted(judgments, key=lambda row: row["id"])
