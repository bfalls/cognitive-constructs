# CC knowledge inspector

Local, read-only evaluation workbench. Use the [E-007 environment](../e007/README.md) and run from the repository root. Only the offline scientific builder and semantic checks require RDFLib. The service requires standard-library Python with SQLite. The browser needs no installation, network dependency or API key.

## Launch

From the repository root on macOS or Linux with `.e007/real-validated.sqlite`:

| Tool | Start in the background | Stop |
| --- | --- | --- |
| npm | `npm run inspector` | `npm run stop-inspector` |
| pnpm | `pnpm inspector` | `pnpm stop-inspector` |

Both start shortcuts open the inspector in your default browser once the listener is ready and return control to your shell. If the browser does not open, use the printed URL (normally [the loopback page](http://127.0.0.1:8765/)). Closing the terminal leaves the service running. Both tools manage the same process per checkout. No Node packages are required. The local log is `.e007/inspector.log`. The direct Python command below runs in the foreground and stops with Control-C.

For a fresh checkout build the index below. Use `.e007/real-validated.sqlite` as the destination to enable the shortcut, or start the service directly with your chosen path.

If you already have the two Bronze files, omit `--fetch` for offline replay. Choose new paths if these outputs already exist. Use trusted local builds only.

```sh
.venv/bin/python -B -m experiments.e007.build --fetch --out .e007/workbench/silver.jsonl
.venv/bin/python -B -m experiments.inspector.build .e007/workbench/view.sqlite --silver .e007/workbench/silver.jsonl
python3 -B -m experiments.inspector.service .e007/workbench/view.sqlite
```

Open [the loopback page](http://127.0.0.1:8765/) in your browser. Stop with Control-C. Use `--port 0` for an available port and follow the printed address. Stop the reader before replacing a file. Discard an index by deleting only its generated SQLite file. No server-side edits or automatic rebuilds occur.

## Inspection exercises

1. **Compare interpretations.** Select the initial BFO_0000066 result or search for “occurs in”. Choose Compare releases. Inspect both domain and range nodes by following the anonymous references through unionOf, first and rest. Inspect each inverse, then its incoming panel. On the RO side follow the chain list and check the order of both arguments. Anonymous identities belong to one release. The orange outline marks unresolved review. See the [interpretation review](../../docs/FOUNDATIONAL-WORLD-MODEL.md#occurs-in-review).
2. **Follow a warrant.** Search for BFO:0000040 or the label prefix “material ent”. Select Parents and Direct, then Derived. Select a neighbor to center a new window. Use Children for the reverse index. The graph represents named subclass relationships only. Raw property expressions, including disabled and deferred forms, are available in the record panels. An isolated graph says nothing about the absence of other axioms.
3. **Check the basis.** Read Warrants and dependencies on the child. Follow the named parent or a premise’s child and look up its matching target. A direct warrant exposes the evidence ID and eligibility. Match it to Source evidence for the Silver triple ID, original terms and assertion ID. A derived route points to the kernel rule instance and its two premises. A definition and an axiom have different evidential roles. The source, release, hash and evaluation revision identify the view.
4. **Review omissions.** Use Incoming, Outgoing, Deferred or Quarantined on the selected subject. Follow list and restriction nodes locally. Empty panels mean no matching indexed records for this view. Neither of the pinned real modules had quarantined triples. Synthetic records exercise that control. Use Next records to replace the current window. Re-select a term to start again.
5. **Explore.** Drag the background to pan. Use wheel, zoom controls and Fit. Search matches prefixes of indexed labels and identifiers. A new search or filter replaces its window. Change source to select the other frozen release. A missing identity in a release cannot be filled by borrowing from the first one.

## Layouts and recorded support

Search for **BFO_0000040** in BFO. Switch between [Radial](screenshots/radial.png) for the centered neighborhood and [Hierarchical](screenshots/hierarchical.png) for parents above children. Arrows point from subclass to superclass even when browsing Children. Hierarchy orders the current window, keeps multiple parents and puts cycle members on the same level. The path selector changes retrieval. Legend checkboxes hide links locally, keeping endpoints available. Orange marks unresolved interpretations, including matching signatures still awaiting review. Amber records are deferred. Red is reserved for explicit conflict or quarantine. The pinned subclass views supply no conflict edges. See the separate [occurs in comparison](screenshots/comparison.png).

Select a dashed arrow or **Explain conclusion** under Warrants and dependencies. Alternatively choose **Justification** and select a derived parent in Conclusion. Next edges pages the available parents. The [material entity → entity trace](screenshots/justification.png) uses the foreground service with `--hops 3` and Hops set to 3. The normal two-hop ceiling leaves one premise unexpanded. A proof hop reads one claim’s recorded warrants, including the rule and its immediate premises. Follow premise arrows into each rule and dashed arrows to the result. Separate rule instances represent alternatives. Shared premises appear once. Select a box to locate its record, then use Source evidence to open the assertion subject’s evidence panel and match the Silver ID. Use Next records if necessary.

The read-only `op=proof` request takes src, id (child), target and hops. It scans at most one grounds page plus a lookahead per expanded claim, matching the exact target in that release. Claims and rule instances count toward the node limit. Each rule and all its links fit together or are omitted. The bounded queue visits each claim once. Incomplete warnings identify depth, page, size, cyclic support or missing records. A page blocked by unrelated warrants may require manual review through Next records. Recorded support describes the returned trace only. Dense windows can still have crossing arrows or crowded labels. Zoom or narrow the request to inspect them.

## Projection and bounds

The [offline builder](catalog.py) reads the initial trusted Silver JSONL, checks manifest metadata, record identities and counts, and reconstructs source graphs for read-only comparison. It calls the unchanged reference adapter with transitivity enabled **separately** for each digest. It records direct Silver edges and rule routes actually present in each completed warrant trace. The object-property reviews are display-only. No union of releases, inference from missing edges, or graph-induced conclusion is permitted. To inspect changed source bytes, make a new reviewed release and build from verified inputs. Build checks are not authentication of untrusted JSONL.

The scientific adapter still materializes the bounded input, blank-node structures and finite evaluator histories offline. It remains subject to the original 120-class limit per view. The synthetic writer streams separate adjacency fixtures without invoking classification. SQLite is a disposable inspection aid. Its indexed keys cover source-scoped identity, alias prefix, direction and relationship, and subject plus detail category. No production or Gold contract depends on SQLite.

The [local service](service.py) serves fixed assets and a small JSON interface. The handler uses a page provider with a query method. The client knows operations and stable terms only. A different reader can supply the same pages. Use GET /api with op=sources, then src and op=search (q), graph (id, side, mode, hops), detail (id, tab) or review (id). Pass each exclusive continuation as after with the same parameters. Search orders folded alias and identity. Graphs use breadth-first order, then neighbor and mode. Details order by record or rule ID. Page cursors depend on this immutable release. Root adjacency can be paged. For clipped deeper branches re-center on a visible neighbor and page its adjacency. Each re-centering begins a new traversal.

| Service option | Default | Allowed |
| --- | ---: | ---: |
| --nodes | 15 including focus | 2–64 |
| --edges | 14 | 1–96 |
| --hops | 2 maximum, UI starts at 1 | 1–4 |
| --page | 12 per result or record window per source | 1–40 |

Each expansion scans at most the edge cap plus one candidate per direction-selected relation kind per visited root. SQL uses indexed continuation keys and a per-request progress cutoff of about one million VM steps. The immutable reader uses a 2 MiB page cache per connection. Requests longer than 8 KiB and responses over 256 KiB fail. A request failure is incomplete coverage. Inspect narrower windows if needed. A hop boundary, a page or a truncated slice cannot certify reasoning completeness.

The [client](app.js) keeps one rendered neighborhood, one search window and one panel window per compared source. Paging replaces visible content. Search, record and graph actions use persistent container handlers. Changing focus aborts superseded requests and discards stale responses. There is no accumulated page cache. A browser abort cannot forcibly stop a SQL call that has already started. No graph-wide API, file download, HTML injection from RDF or external CDN is required. The service binds IPv4 loopback and assumes a trusted machine, small curated literals and one operator. Snapshot consistency requires leaving the open index unchanged.

### Frontend lifetime

The HTML loads plain scripts in dependency order. [Request handling](requests.js) owns cancellation and cleanup by slot. [Layout](layout.js) computes label sizes, positions and edge geometry only for the returned window. The [SVG viewer](viewer.js) owns drawing, pan, zoom, fit and input delegation. [Application controls](app.js) coordinate selection, navigation and panels. The service explicitly allowlists the scripts.

A redraw clears text and action identities before reusing SVG groups. Spare vertex and relation groups are bounded by the largest respective window seen in that tab. The viewer retains no graph response, traversal path or layout cache between draws. This trades a small bounded set of empty shapes for less repeated allocation.

## Validation and workload replay

Run from the repository root after Bronze acquisition.

```sh
.venv/bin/python -B -m experiments.e007.semantics BFO_0000066
.venv/bin/python -B -m unittest experiments.e007.test_pipeline experiments.e007.test_semantics experiments.inspector.test_inspector
python3 -B -m unittest discover -s tests
```

To repeat the [browser workload](../../docs/EXPERIMENTS.md#e-007-source-comparison-and-inspection), install Node and optional Playwright Core in the ignored scratch directory. Use an already installed compatible Chromium binary for CHROME. The measurement harness starts its own disposable loopback process for each file. Use POSIX ps with RSS in KiB. Set a memory/time guard appropriate to your machine. The driver recognizes the scientific smoke path by “real” in its filename.

```sh
npm install --prefix .e007/bench playwright-core@1.56.1 --ignore-scripts --no-audit --no-fund
export NODE_PATH="$PWD/.e007/bench/node_modules"
export CHROME="/absolute/path/to/chromium"
for n in 1000 10000 100000; do
  .venv/bin/python -B -m experiments.inspector.build ".e007/star$n.sqlite" --star "$n"
done
node experiments/inspector/measure.cjs .e007/star1000.sqlite .e007/star10000.sqlite .e007/star100000.sqlite
TIGHT=1 node experiments/inspector/measure.cjs .e007/star100000.sqlite
```

For the scientific smoke check, pass the verified scientific index with “real” in its filename. The driver uses the existing three-hop option for that run. To refresh the captures from the repository root, run

```sh
SHOTS=experiments/inspector/screenshots node experiments/inspector/measure.cjs .e007/real-validated.sqlite
```

See the [layout replay results](../../docs/EXPERIMENTS.md#e-007-inspector-layout-replay).

The synthetic star uses exact node names generated by the builder. It carries no scientific evidence or warrants.


### Longer memory replay

After setting NODE_PATH and CHROME as above, repeat the [memory diagnosis](../../docs/EXPERIMENTS.md#e-007-inspector-memory-diagnosis) with the existing indexes.

```sh
BATCHES=10 node experiments/inspector/measure.cjs .e007/star100000.sqlite .e007/real-validated.sqlite
```

BATCHES accepts 1–20 and defaults to one. Each star batch repeats 100 searches and selections in the same tab. With multiple batches the real driver alternates 100 hierarchical and justification requests per batch after checking the three-hop trace. The first completed batch establishes the comparison window. The driver checks document and listener counts, flags successive DOM growth and prints post-collection samples. Renderer RSS includes browser instrumentation and allocator effects. Compare the same window after warm-up and keep the browser configuration fixed.
