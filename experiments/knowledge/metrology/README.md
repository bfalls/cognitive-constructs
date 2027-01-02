# Offline measurement reader

Use the [scientific environment](../../../docs/KNOWLEDGE-OPERATIONS.md#scientific-replay) and Poppler pdftotext with layout support. Start at the repository root. Use a verified scientific parent with the [E-011 history](../../../docs/EXPERIMENTS.md#e-011-binding-and-final-registry). The child uses the same registry staging, content store and completed run receipts. No activation of another parent is needed.

## Build and read

Set BASE to the parent directory, CHILD to a separate new private registry and CACHE to a directory containing the three PDFs named in [pins](pins.json). For this trial use `.e007/e011/verified` and `.e007/e012/incoming` as BASE and CACHE. Obtain the pinned publisher files locally if absent. The optional compile flag `--online` allows retrieval on cache misses. Keep the sources under their recorded terms.

```sh
PYTHONPATH=.venv/lib python3 -B -m experiments.knowledge.metrology --base "$BASE" --root "$CHILD" compile --cache "$CACHE"
```

Use the returned run field as CURRENT. The Silver digest identifies content. The run identifies its validation. Repeat with `--event 1` before `compile` in the same child for JANUARY. Use explicit historical selection on historical reads too. A revision of the bound parent, policy, adapter or operations requires recompilation. Reacquire corrupt bytes by digest before use. Preserve prior receipts for their original scope.

```sh
PYTHONPATH=.venv/lib python3 -B -m experiments.knowledge.metrology --base "$BASE" --root "$CHILD" replay "$CURRENT"
PYTHONPATH=.venv/lib python3 -B -m experiments.knowledge.metrology --base "$BASE" --root "$CHILD" explain "$CURRENT" precision
PYTHONPATH=.venv/lib python3 -B -m experiments.knowledge.metrology --base "$BASE" --root "$CHILD" evaluate "$CURRENT" < "$REQUEST"
```

REQUEST is a private JSON file with reports matching the [record types](../../../src/metrology/model.py), unit as a target symbol and query as one or two report IDs. Send numerical fields as exact strings and clock values as integers. The [reader](service.py) assembles a private evidence scope for each invocation. The Python interface can retain a review and apply authenticated local audit decisions over multiple queries. Treat returned explanations as private because they retain source testimony. Caller authentication is external.

## Reproduce the experiment

Use an unused output filename for LOG. Only the following driver reads the [fictional reports](../../e012/reports.json) and [expected answers](../../e012/expectations.json).

```sh
PYTHONPATH=.venv/lib python3 -B -m experiments.e012.controls "$CHILD" "$BASE" "$CURRENT" "$JANUARY" "$LOG"
```

For a deterministic comparison set PYTHONHASHSEED to 17 then 91 in separate shells. Use new child registries and log files. Compare the complete logs and Silver digests. Registry run identifiers vary. See [E-012 results](../../../docs/EXPERIMENTS.md#e-012-offline-results).
