# E-009 local replay

Read the [frozen selection](module.json), [pre-run controls and results](../../docs/EXPERIMENTS.md#e-009-role-separated-units) and [three publisher pins](../knowledge/uo-review.json). Credit the Units Ontology authors and contributors. The comparison uses the original bytes with an extracted, role-specific view. Retain the [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) terms for July and October. January requires local-only review pending confirmation of redistribution rights. Keep publisher graphs and the generated ledger in the ignored research area.

## Prepare

Use the [E-007 environment](../e007/README.md) from the repository root. Set `E009_ROOT` to a local registry containing the three original sources. The recorded trial used `.e007/e008-final`. For a fresh, separate cache run the following commands once with network access.

```sh
export E009_ROOT=.e007/units-review
for tag in v2026-01-16 v2026-07-31 v2026-10-12; do
  .venv/bin/python -B -m experiments.knowledge --root "$E009_ROOT" historical "$tag" --fetch || break
done
```

## Offline trial

Choose fresh output filenames. The CLI refuses overwrites. Keep the E-007 pins available for the existing regression suite.

```sh
.venv/bin/python -B -m unittest experiments.e009.test_units.Controls -v
.venv/bin/python -B -m unittest experiments.e009.test_units.Grounded -v
PYTHONHASHSEED=17 .venv/bin/python -B -m experiments.e009.review --root "$E009_ROOT" --out .e007/units/17.json
PYTHONHASHSEED=91 .venv/bin/python -B -m experiments.e009.review --root "$E009_ROOT" --out .e007/units/91.json
cmp .e007/units/17.json .e007/units/91.json
shasum -a 256 .e007/units/17.json
```

Each output contains the plan identity and three independent views. Under each inventory, the role table points back to source declarations. The ledger gives canonical slice triples, the original interpretation and a disposition. Resolve a witness leaf against the ledger in that same view. Canonical anonymous labels are local to the extracted graph. The exclusions map records external declarations, while the artifact digest permits inspection beyond the cut. A rule instance carries its local ID and premise order. Test annotations and audit withdrawals are synthetic. The trial runs the kernel only in ephemeral review objects and never advances the release history.

