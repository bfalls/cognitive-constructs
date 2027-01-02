# Scientific Knowledge Workbench

Local, read-only evaluation workbench. Use the [E-007 environment](../e007/README.md) and run from the repository root. The frozen ontology index requires standard-library Python and SQLite. Scientific readers also verify the recorded Python profile and local RDFLib and pyparsing versions. The browser needs no installation, network dependency or API key.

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

## Reader scope

The [service](service.py) serves one interface on loopback. The original ontology inspector opens first and queries its independent frozen index. The other tabs open the [scientific reader](workbench.py) on demand. The short commands above use the following verified checkout defaults. The foreground equivalent is

```sh
python3 -B -m experiments.inspector.service .e007/real-validated.sqlite --science .e007/e011/verified --metrology .e007/e012/verified17 --receipt d15ae3f78ce94c14a49724d5e2177091 --port 8765
```

Use the Python and dependencies from [scientific replay](../../docs/KNOWLEDGE-OPERATIONS.md#scientific-replay). The handler adds the checkout’s `.venv/lib` if present. An incompatible interpreter or package version can prevent verification. Check the parent, selected event and dependencies if the explorer fails. If the receipt is unavailable, check the child history and parent binding. The ontology panel uses a separate data source. Stop the service before replacing registries or the frozen index. No request builds, activates, revokes, migrates or fetches a release.

The operator supplies trusted paths at startup. The parent reader verifies the selected publication and its build profile. The default files match [E-011 event 5](../../docs/EXPERIMENTS.md#e-011-binding-and-final-registry) and [E-012](../../docs/EXPERIMENTS.md#e-012-offline-results). The default above identifies the successful validation record for that object and event. For another build, pass the exact successful validation run with `--receipt`. The metrology service checks the run status, parent manifest, scientific object, parent event, catalog profile and pinned inputs. A content digest alone cannot select a validation run. The loopback page displays the event, manifest, scientific object and receipt under Registry identity.

Select Event history to populate the selector. Use Active event to follow activation. A numbered selection is an explicit historical read, including when its number equals the active event. Select an event to inspect its releases, validation and withdrawal state. The verified17 receipt for event 1 is `7c5657e4ca2e4fe1bcfe67d2271481a4` and for event 2 is `80cdd5cdd91b4b7b9a568f3e42152591`. To replay a measurement there, use the corresponding `--receipt` and then select the matching event. Event 3 shares a manifest with 1, and event 4 with 2. The receipt remains bound to the original event. The historical selector never changes the active registry.

The selected Silver subject inventory and frozen ontology index have different releases and roles. Use [the ontology exercises](#inspection-exercises) for the release comparison and dependency graphs. A shared identifier is a lookup across scopes. Publisher aliases, factors and relationship objects are testimony. A missing named subject may still occur as an object, in an anonymous expression or in another source. The SI authority and local interpretations appear separately in the evidence. The [measurement reader contract](../knowledge/metrology/README.md) governs licensed operations.

## Workbench walkthrough

Start in **Scientific Console** with **Active event**. Type each command into the Scientific command field and press Run. Symbols are case sensitive. The live event for this walkthrough is 5.

| Exercise | Where and what to do | Expected observation and meaning |
| --- | --- | --- |
| 1. Definition | Knowledge Explorer → `search metre` → choose M in the QUDT unit vocabulary. | Read the publisher’s base-unit definition and aliases. Expand Publishers for release, attribution and digest. The definition belongs to that release. |
| 2. Relationships | Run `ontology metre`. Open Publisher links and follow a quantity kind or dimension vector, then return via Recent commands. Use Next page. | The metre has 56 named statements in this view. Predicate labels distinguish types, quantity kinds and other links. Each statement identifies its source. Anonymous expressions are outside the named window. |
| 3. Length | Scientific Console → `convert 100 cm to m`. | Accepted, exact value 1 m. Check the ratio 1/100. The selected quantity kind is Length. |
| 4. Mass | Run `convert 1 mg to kg`. | Exact value 1/1000000 kg. Inspect the two licensed mappings for the mass reference. |
| 5. Time | Run `convert 1 ms to s`. | Exact value 1/1000 s. Symbol case matters. Use `convert 1 a to m` to see alternate source IDs before asking the reader. |
| 6. Measurement | Measurements → Load synthetic pair → Evaluate evidence → target `m` → Run measurement. Expand uncertainty in Exact output. | The first fictional report supplies 12.30 cm, standard uncertainty 0.05 cm and resolution 0.01 cm. Read **123/1000 m**, **1/2000 m** and **1/10000 m** respectively. Support is conditional on the fixture’s testimony. Arithmetic only leaves evidence unevaluated. |
| 7. Justification | With the measurement displayed, choose Evidence and Justifications or enter `why`. Expand grounds, proofs, licensed rules and registry identity. Then open Measurement rules. | Follow event and calibration dependencies, clause references, rule identity and exact conversion evidence. Each review is private. A standards interpretation alone provides no calibration for a real instrument. |
| 8. Refusal | Scientific Console → `convert 1 m to s`. | Withheld. No numerical output. Inspect the missing scoped mapping. A shared mathematical representation supplies no license. |
| 9. Deferred unit | Run `search unit inch` → IN or `describe http://qudt.org/vocab/unit/IN`. Then run `convert 1 in to m`. | The inch has publisher testimony and a deferred mapping. The conversion is withheld for lack of a licensed decimal path. |
| 10. Inventory limit | Run `search electron`, then `search electronXYZ1234`. | Event 5 returns 133 matching subjects, including electronvolt, in ten-row pages. The second search returns zero. A name hit supplies neither an electron theory nor an etymology. |
| 11. Historical license | Event history → select 1, then 2, then 5. After each selection run `convert 100 cm to m` and open `why`. Restore Active event. | Event 1 withholds the result. Events 2 and 5 return 1 m. Compare the event and manifest even for identical values. The default measurement receipt applies only to event 5. |
| 12. Inventory and decisions | Knowledge Coverage → expand acquired, records, mappings and metrology. | Read 6,572 distinct subjects, 2,945 units, 1,247 kinds, 33 prefixes and 249 dimensions. Mapping decisions comprise 55 accepted, 2,886 deferred, four unknown and zero conflicting. The child adds 41 interpretations, 27 relations and four operations. |

### Console and reports

Use `help`, `search TEXT`, `describe TERM`, `ontology TERM`, `convert VALUE UNIT to UNIT [as KIND]`, `measure`, `why`, `sources`, `coverage` and `events`. The buttons also support `rules` and `boundary`. Search filters include `search class length`, `search individual length`, `search property symbol`, `search kind Length`, `search prefix centi` and `search unit inch`. The property filter uses observed predicate positions among named subjects. Coverage counts distinct predicates separately from predicates with descriptions. Coverage counts overlapping roles once per subject and source descriptions separately. Unknown search means the selected named inventory supplied no match.

Use an exact ID, alias or symbol as a single token. Choose a button to resolve ambiguous terms or enter a full IRI. For example, use `convert 1/3 cm to m as Length` for 1/300 m. Decimal previews have 15 significant digits. Python retains the rational result. An unknown symbol, exponent notation, zero denominator or number over 80 characters is rejected. Use `why` after a conversion, measurement or concept to replay the last request in the same verified scope. With no preceding answer the evidence panel starts at the source inventory.

For a private case, choose Clear reports, select an operation and open the report groups. Include IDs for each report and physical event. Supply the bearer, property, kind, conditions, reading, unit, reporter, evidence origin, dependencies and clock values. Add resolution, standard or expanded uncertainty, interval interpretation, reference, calibration, traceability and other available metadata. Use one `name=value` per line for conditions, one dependency per line, and `[]` for known empty lists. Blank testimony may lead to an invalid or unsupported evaluation. The inspector supplies no audits or authentication of a caller’s testimony. Clear reports before leaving a shared machine.

**Compare** evaluates both reports on the chosen basis. The synthetic pair yields an undetermined relation. **Difference** requires a declared model. To reproduce a hypothetical arithmetic exercise, reload the pair, choose target `m`, select Difference and inspect the first scope. Copy its digest to Scope, supply basis `synthetic linear case`, covariance `0` in m², sensitivities `1,-1`, and an assumption such as `stipulated independent for demonstration`. Mark the budget complete only for this stipulation and run. The synthetic difference is zero with variance 1/3200000 m². Dependence and covariance require separate support in a real case.

### Bounds and limitations

Loopback is intended for one trusted local operator. Same-origin JSON POSTs require exact host and origin plus a custom header. Measurement bodies are limited to 32 KiB and replies to 256 KiB. The browser uses text nodes, bounded command recall (12), one previous query for evidence replay and two editable reports. The service stores no reports, login sessions or answer history. Reader objects are shared across clients for only one event at a time. Request content does not enter URLs or server logs. Each evaluation builds its own review. Browser memory is private to the page. Clear reports or close the page to discard inputs.

SQLite opens registry histories read-only with live change detection. The scientific guard runs around queries. A changed registry invalidates the shared reader and a changed scope rejects replay. Immutable artifact files are assumed to remain content-addressed. A visible page rechecks periodically, so an existing display can lag a registry edit until the next check. Hidden pages clear answers. There is no push invalidation. Aborting an obsolete browser request prevents rendering its answer but cannot interrupt Python already in progress.

Search and named statements use ten-row windows. Larger explanation sections expand ten fields at a time. Subject selection verifies the source statement object and decodes the requested subject. Conversion proofs can be larger than a search page. Oversized replies fail explicitly. Event history uses windows of 100. The service serializes requests and keeps one verified view. Switching history incurs verification and memory allocation. The publisher link graph is page-local, with full text predicates below it. The frozen ontology inspector retains its own [limits](#projection-and-bounds). This local trial has no multi-user authentication or production concurrency guarantees.

## Workbench checks

These are release-reader regressions against [E-011](../../docs/EXPERIMENTS.md#e-011-binding-and-final-registry) and [E-012](../../docs/EXPERIMENTS.md#e-012-offline-results). They exercise the UI integration without compiling the releases again. Use the browser environment under [workload replay](#validation-and-workload-replay) with a compatible installed Chrome. Run from the repository root.

```sh
python3 -B -m unittest discover -s tests
PYTHONPATH=.venv/lib python3 -B -m unittest experiments.e007.test_pipeline experiments.e007.test_semantics experiments.inspector.test_inspector experiments.knowledge.test_lifecycle experiments.e009.test_units
PYTHONPATH=.venv/lib python3 -B -m unittest experiments.inspector.test_workbench
export NODE_PATH="$PWD/.e007/bench/node_modules"
export CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
node experiments/inspector/workbench.cjs
node experiments/inspector/measure.cjs .e007/real-validated.sqlite
BATCHES=3 node experiments/inspector/measure.cjs .e007/star1000.sqlite .e007/star10000.sqlite .e007/star100000.sqlite
TIGHT=1 node experiments/inspector/measure.cjs .e007/star100000.sqlite
BATCHES=10 node experiments/inspector/measure.cjs .e007/star100000.sqlite .e007/real-validated.sqlite
```

**Local results.** All 38 kernel and console checks, 53 pipeline and inspector checks and 13 additional workbench checks passed. [Reader controls](test_workbench.py) use private registry copies for changes to publication, withdrawal and validation. The [browser workload](workbench.cjs) verified the graph, source pages, conversion acceptance and refusal, historical scope, private pair, comparison, difference, tab isolation, clear action, late response rejection and request bounds. The original measurement harness passed the real comparison, justification and release-navigation checks, synthetic stars and tight control. Both package-manager pairs and the direct Python loopback workflow were exercised.

At the start of the repeated scientific workload, after 30 requests and after 90 requests, the server RSS samples were 226.3, 102.6 and 102.6 MiB. The corresponding Chrome heaps after collection were 2.45, 2.53 and 2.58 MiB. The page had 578 elements each time. These samples follow historical switching and include allocator effects. They do not establish a peak or a long-run ceiling. In the ten-batch graph workload the real proof view ended at 29.3 MiB server RSS, one document and 78 listeners. The two registry histories, 38 parent objects, six child objects and frozen index retained their digests. The file inventories covered 56 parent files, 13 child files and the SQLite index. The adapter verified event 5 and matched the scientific and metrology identities to the recorded results. Lifecycle controls used disposable copies. No publication, report upload or builder was needed.

## Inspection exercises

1. **Compare interpretations.** Select the initial BFO_0000066 result or search for “occurs in”. Choose Compare releases. Inspect both domain and range nodes by following the anonymous references through unionOf, first and rest. Inspect each inverse, then its incoming panel. On the RO side follow the chain list and check the order of both arguments. Anonymous identities belong to one release. The orange outline marks unresolved review. See the [interpretation review](../../docs/E-007.md#occurs-in-review).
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

To repeat the [browser workload](../../docs/E-007.md#e-007-source-comparison-and-inspection), install Node and optional Playwright Core in the ignored scratch directory. Use an already installed compatible Chromium binary for CHROME. The measurement harness starts its own disposable loopback process for each file. Use POSIX ps with RSS in KiB. Set a memory/time guard appropriate to your machine. The driver recognizes the scientific smoke path by “real” in its filename.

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

See the [layout replay results](../../docs/E-007.md#e-007-inspector-layout-replay).

The synthetic star uses exact node names generated by the builder. It carries no scientific evidence or warrants.

### Longer memory replay

After setting NODE_PATH and CHROME as above, repeat the [memory diagnosis](../../docs/E-007.md#e-007-inspector-memory-diagnosis) with the existing indexes.

```sh
BATCHES=10 node experiments/inspector/measure.cjs .e007/star100000.sqlite .e007/real-validated.sqlite
```

BATCHES accepts 1–20 and defaults to one. Each star batch repeats 100 searches and selections in the same tab. With multiple batches the real driver alternates 100 hierarchical and justification requests per batch after checking the three-hop trace. The first completed batch establishes the comparison window. The driver checks document and listener counts, flags successive DOM growth and prints post-collection samples. Renderer RSS includes browser instrumentation and allocator effects. Compare the same window after warm-up and keep the browser configuration fixed.
