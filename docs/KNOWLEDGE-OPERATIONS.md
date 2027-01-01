# Knowledge operations

[Decision D-006](DECISIONS.md#d-006--knowledge-pipeline-lifecycle) authorizes this work. **Implemented locally** with SQLite, immutable files and the E-007 evaluation environment. The publication scope is experimental Silver. The two scoped review views exercise existing kernel controls. Scientific approval, Gold services and distributed deployment remain proposals. See [E-008 results](EXPERIMENTS.md#e-008-local-knowledge-lifecycle).

**A new upstream release is a candidate for evaluation.** Discovery can run unattended. Acquisition preserves testimony, compilation gives it an interpretation, admission evaluates its grounds, and publication makes a checked view available. Each transition needs its own recorded outcome. A publisher may correct a definition while leaving the identifier unchanged. A correct deduction under the earlier definition can then answer the wrong question.

Apply [D-003](DECISIONS.md#d-003--automated-learning-with-evidence-based-revision-protection) and [D-004](DECISIONS.md#d-004--objective-reality-and-truth-seeking) throughout. Reality is independent of publisher and CC judgments. Retain what the publisher asserted even when CC suspends judgment. Admit evidence under explicit policy and distinguish provisional judgments from deductions with warranted premises. Automated review may handle qualifying changes. Publication authority alone supplies no evidence.

**Contract and implementation.** The following sections describe the intended lifecycle. The [local procedure](#normal-operation) specifies available commands and their gates. Items beyond the [implemented scope](#implementation-sequence) remain design goals.

## Release discovery

The GitHub adapter records each complete per-source scan, including stable and prerelease metadata. Publication intervals use the publisher timestamp. The controls below also describe future scheduling and raw-response retention.

Register source ID, publisher, official history endpoint, stable and preview channels, supported variants, expected version fields, license location and check interval. Seed the registry from these observations of publisher histories. Dates below identify releases by tag. Refresh before selecting pins.

| Publisher history | Observed tags and cadence |
| --- | --- |
| [BFO 2020](https://github.com/BFO-ontology/BFO-2020/releases) | One listed release, `release-2024-01-29`. Insufficient intervals to estimate frequency. |
| [Relation Ontology](https://github.com/oborel/obo-relations/releases) | `v2025-06-24`, `v2025-12-17`, `v2026-09-04` span unequal gaps of roughly six and nine months. |
| [Units Ontology](https://github.com/bio-ontology-research-group/unit-ontology/releases) | Four 2026 tags dated Jan 9, Jan 16, Jul 31 and Oct 12, following May 23, 2023. Irregular spacing. |

Page through history to a verified boundary. Retain raw response digest, retrieval time, version IRI, tag, resolved commit, publisher publication time, assets and first/last observation. Keep publication times separate from version dates. Track intervals between distinct stable publications, sample size, last successful check and next check. Daily polling is a candidate. Mark incomplete scans, rate limits and outages as gaps, retry with backoff and preserve the last complete inventory. Alert on moved tags, changed bytes, missing releases and withdrawn rights. Investigate before changing locks.

## Identities and history

| Identity | Immutable reference |
| --- | --- |
| Upstream release | Publisher, dataset, exact version and resolved revision. Retain the publisher’s own numbering. |
| Artifact | SHA-256 of original bytes. Link each occurrence to release, variant, rights and retrieval record. Identical bytes may have multiple origins. |
| Build and evaluation inputs | Separately pin compiler revision, environment lock, extractor, mapping, rule set, evidence policy and publication policy by version and digest. |
| CC baseline | Independent CC ID, optionally date plus sequence, bound to a canonical manifest digest. A mapping correction alone can create a successor. |
| Run and event | Give each operation a run ID and retry key. Give each committed activation a separate ordered event ID, including a return to a prior baseline. |

Keep an append-only journal across restarts. Record actor, authority, request, input digests, expected active event, start and end times, attempts, verified checkpoints, outputs, counts, errors, reason and linked reports. Expose running, interrupted, failed, rejected and completed states. Deduplicate retries by operation key and immutable inputs. Reject key reuse with changed parameters. Keep volatile observations outside deterministic build outputs.

## Bronze acquisition

Acquire complete selected publisher files, including required imports, into staging. Inventory full, base, core and other modular variants separately with their declared coverage. Preserve original bytes per release, publisher and artifact ID, acquisition URL and instant, upstream version, checksum and algorithm, license and attribution, format, dependency pins, superseded release and acquisition failures. Verify independently published checksums when available. Record locally calculated digests as replay controls. Resolve imports recursively to pinned artifacts and flag gaps. Never replace an earlier release in place. Prefer external artifact storage with small permitted fixtures, manifests, mappings and build recipes tracked locally. Block publication on unresolved distribution rights or missing essential imports.

Verify size, digest, format and embedded version against the reviewed source lock. Quarantine mismatches. Use content-addressed storage. Install verified bytes once under their digest and make the release-to-artifact binding immutable. For extraction pin the complete parent, seed IDs and roles, closure algorithm, included expressions, exclusions and output digest. Preserve publisher modules separately from CC extractions. The [units screen](E-007.md#candidate-units-module) bounds the proposed scientific trial even when acquisition covers the whole selected file.

Keep raw releases, locks, compiler inputs and published manifests for every replayable revision. Before removing abandoned staging objects, check references from retained runs, active leases and historical manifests. Record any rights-driven loss of replay coverage.

## Normal operation

Run from the repository root with the [E-007 environment](../experiments/e007/README.md). Python 3.11+ on a local POSIX filesystem with hard links, advisory locks and SQLite is required. Use the same interpreter and pinned packages for replay. The examples use a fresh ignored directory. Choose a new directory for an independent trial.

```sh
cck() { .venv/bin/python -B -m experiments.knowledge --root .e007/trial "$@"; }
cck --help
cck status
cck verify --manifest experiments/e007/manifest.json --cache .e007/bronze
```

If the cache is empty, append `--fetch` to the verify command to acquire the exact reviewed commits over HTTPS. Verify checks every byte and import header. Supply the complete schema 1 lock including transitive imports. Resolution uses local ontology or version IRIs, with ambiguity and gaps fatal. The RDF parser never downloads imports. Keep the returned lock digest for later builds.

### Build and inspect offline

Copy the returned lock into `LOCK`. Select event 0 only for an empty registry. A fresh full build against a different active event needs a new name. An identical build under the same name and predecessor returns the same content identity.

```sh
cck build --full --lock "$LOCK" --name cores-1 --expect 0
cck inspect cores-1
cck impact cores-1
cck replay cores-1
cck --run-id check-cores validate cores-1 --expect 0
cck status
```

Read the coverage counts and separate views. Use `cck show DIGEST` for a lock, validation report, comparison or dependency index. The manifest’s Silver digest locates the E-007 JSONL under `.e007/trial/objects/DIGEST`. Pass that read-only file to the [inspector builder](../experiments/inspector/README.md#launch) with a fresh output path after verification. Keep the derived viewer index disposable.

Inspect a route’s evidence ID or a release SHA-256 using `cck impact cores-1 --seed ID`. Multiple seeds form a union. The reverse index follows source, scoped assertion, rule instance, route and conclusion. Shared content IDs can affect both views. The index records available positive routes in the bounded fragment. New joins, novel opposition and hidden common sources require a full rebuild. Every impact report requires that rebuild, even for an empty result.

### Activate in a local trial

The reason and run ID record the local operator’s intent. Only proceed after a passing validation. The latest committed event is the sole active reference. Each activation checks the exact manifest, validation receipt, runtime, referenced content, revocations and expected event under a SQLite write transaction. One event can win per predecessor. A later return to the same baseline has a new event number.

```sh
cck --run-id activate-cores publish cores-1 --validation check-cores --expect 0 --reason initial-control
cck history
cck build --full --lock "$LOCK" --name cores-2 --expect 1
cck --run-id check-second validate cores-2 --expect 1
cck publish cores-2 --validation check-second --expect 1 --reason replay-control
cck rollback cores-1 --expect 2 --reason restore-original
cck replay cores-2
cck status
```

The second release above exercises lineage on identical inputs. Its Silver digest should match the first. The third event should target cores-1. Historical replay only compares outputs. A rollback requires a previously activated, eligible target with intact validation and compatible runtime. Use `cck revoke cores-2 --reason defect` to block a target permanently in that registry. A revoked active event remains visible as revoked until explicitly replaced. Stop use of affected answers and review eligibility against subsequent corrections before rollback.

### Discover and acquire

```sh
cck sources
cck discover --source uo
cck releases uo
cck variants uo v2026-10-12
cck acquire uo --release v2026-10-12 --variant base
```

Use `discover --all` or scan each publisher separately. Pass `--config PATH` to `sources` or `discover` for a reviewed [source configuration](../experiments/knowledge/sources.json). The scan records a normalized inventory and observation time per completed source. Compare added, changed and missing tags, release publication times, stable intervals and pinned commits. An incomplete source scan preserves its previous complete inventory. Check the failed request in history before retrying. A moved tag requires explicit investigation. An existing source/tag/variant selection always reads the original pin.

`variants` checks configured paths at the resolved commit and lists assets. Acquisition downloads a whole selected repository file, checks its publisher tree blob identity and computes SHA-256. Supply `--sha256 DIGEST` for an independent expected checksum. Keep the returned pin digest. `verify --pin DIGEST` rechecks the bytes and header. `lock PIN ...` combines selected licensed RDF/XML files and checks explicit imports offline. Review path, version, attribution and rights before reuse. A new release has no authority to expand the E-007 review policy.

### Repeat the historical comparison

The [three E-008 pins](../experiments/knowledge/uo-review.json) allow direct replay without a new release scan. Omit `--fetch` after the bytes are present. These commands produce review reports only.

```sh
cck historical v2026-01-16 --fetch
cck historical v2026-07-31 --fetch
cck historical v2026-10-12 --fetch
cck diff uo v2026-01-16 v2026-07-31 --variant base
cck diff uo v2026-07-31 v2026-10-12 --variant base
```

Use `cck show REPORT_DIGEST` to inspect old and new RDF terms. Review [observations and limits](EXPERIMENTS.md#e-008-local-knowledge-lifecycle) before designing a scientific module.

### Recover a run

- Commands return JSON. Success exits 0, operation errors exit 1 and argument errors exit 2. Put `--run-id ID` before the verb for retryable writes. Retain the receipt. Reuse the same key only for the same request.
- Check `cck status` and `cck history`. Use `cck cleanup ID` to remove abandoned staging after the process releases its lock, then `cck resume ID`. Recovery restarts from verified objects. Partial transfers restart at byte zero. Complete imports can be reused. A committed event returns its receipt on retry. A completed request returns its recorded result. Use a fresh run for a new integrity check.
- If a validation failed, read its report in history, correct the inputs and validate afresh. If the expected event advanced, inspect the new predecessor and rebuild against it. Keep the old candidate.
- For corruption use `cck restore DIGEST --file BACKUP` with independently retained matching bytes. It checks the requested SHA-256 and isolates a damaged file before replacement. Recheck pins and run replay. Maintain a quiescent backup of the entire registry including SQLite, objects and toolchain. A digest alone cannot reconstruct lost bytes.

### Scientific replay

[Scientific Silver](EXPERIMENTS.md#e-011-reusable-scientific-silver) extends the same registry with a schema 2 lock. [Prepare](../experiments/knowledge/science/__main__.py) copies verified core objects and publisher pins into an isolated research store. A prepared lock does not activate a view. Existing schema 1 commands still handle the separate cores.

The tested local root is `.e007/e011/verified`. Use the [E-007 environment](../experiments/e007/README.md) from the repository root. Supply `PYTHONPATH=.:.venv/lib` when using the flattened local dependency directory. Readers need the object store and its SQLite event history. The comparison harness and network can stay offline.

```sh
export SCI_ROOT=.e007/e011/verified
python3 -B -m experiments.knowledge.science --root "$SCI_ROOT" convert Length cm m 100
python3 -B -m experiments.knowledge.science --root "$SCI_ROOT" convert Mass mg kg 1 --brief
python3 -B -m experiments.knowledge.science --root "$SCI_ROOT" convert Length cm m 100 --event 1 --brief
python3 -B -m experiments.knowledge.science --root "$SCI_ROOT" audit
python3 -B -m experiments.knowledge.science.controls "$SCI_ROOT" .e007/e011/pairs-replay.json
```

A full receipt binds the request to an event, source digests, authority rows, original identifiers, reference proofs and rule versions. Use exact IRIs for ambiguity. Treat a withheld answer as a scoped refusal. A view cannot silently advance to a later publication. Open a new view after a switch. Revocation also blocks historical reads. The CLI opens the object and checks its ledger against the manifest. No ontology recompilation occurs during conversion.

**Build inputs.** Keep original files outside Git. The local cache `.e007/e011/incoming` uses [pin names](../experiments/knowledge/science/pins.json) as filenames. The archive supplies the named OWL member. The core cache and prior registry are read only. Retain the E-008 local registry under `.e007/e008-final` or point the prior option at an equivalent verified object store with both cores and the three [UO releases](../experiments/knowledge/uo-review.json). Only the listed SHA-256 digests are eligible. The optional online mode retrieves missing pinned web objects. Page drift requires separate source review. Keep the exact local bytes for replay. Preserve the [BIPM terms](https://www.bipm.org/en/copyright) and all publisher notices.

- The QUDT.org contributors’ v3.5.5 release is CC BY 4.0 with embedded third-party terms. Keep its notices, including UCUM. Verify the publisher archive digest, one bounded combined OWL member and both transitive import targets. Preserve LinkedModel.org VAEM attribution and share-alike terms and [W3C SKOS notices](https://www.w3.org/TR/skos-reference/). Import metadata carries no conversion authority.
- Credit Units Ontology authors and contributors under the lock-specific rights. The default UO graph is a complete selected OWL release. The separate historical base slices are comparison evidence. January's missing rights entry keeps the corresponding objects, derived data and history local. The registry has no distribution grant.
- Credit BIPM for the [reference table](https://www.bipm.org/en/measurement-units/si-base-units) and [prefix table](https://www.bipm.org/en/measurement-units/si-prefixes). Restrict these captured pages to local research under [BIPM terms](https://www.bipm.org/en/copyright). The pinned authority uses the decimal prefixes and the six selected non-temperature references. The complete pages remain in Bronze.

For an ordinary new candidate in a compatible registry, run the following with an unused name, the current event number, and the lock returned by prepare. Use the exact run ID of a successful validation. Preserve each prior grant and proof in its original event.

```sh
python3 -B -m experiments.knowledge.science --root "$SCI_ROOT" prepare v2026-10-12 --cache .e007/e011/incoming --prior .e007/e008-final
```

Feed that lock to the existing [build and validation procedure](#build-and-inspect-offline), then use the [explicit local event gate](#activate-in-a-local-trial). The compiler evaluates mappings automatically within the pinned scope. Technical activation requires an expected predecessor, validation proof and reason. Use ordinary impact, replay and rollback commands. For a full isolated correction study select an empty directory. The revision command supplies distinct run names.

```sh
PYTHONHASHSEED=17 python3 -B -m experiments.knowledge.science.revision --root .e007/e011/replay-local --cache .e007/e011/incoming --prior .e007/e008-final
PYTHONHASHSEED=91 python3 -B -m experiments.knowledge --root .e007/e011/replay-local replay MANIFEST
```

Replace `MANIFEST` with the displayed active digest. Use a new destination for reports. Reserve the registry’s validation operation for candidates, since it runs the existing regression gate. For routine calculations use the reader directly. See the [measured release check](EXPERIMENTS.md#e-011-offline-release-check) for the original checks and [final identity](EXPERIMENTS.md#e-011-binding-and-final-registry).

**Profile changes.** Candidate replay binds the source catalog, compiler versions, mapping rules, evidence tables and reader. A change requires rebuilding and validating under that profile. The revision driver and external comparison scripts stay outside the interpretation digest. Older local research objects require their original toolchain for exact historical replay. Pending rights and manifest gates remain binding. For the current [verified manifest](EXPERIMENTS.md#e-011-binding-and-final-registry) use a fresh output filename with the all-pairs command.

## Release comparison

The local comparator preserves anonymous RDF components, named boundaries, component multiplicities and ordered list links. It reports changed incident terms, both sides of changed components and graph equality. Added and removed counts refer to named subjects. Isomorphic parses with different file digests indicate a serialization difference under the pinned parser. The [E-007 comparison rules](FOUNDATIONAL-WORLD-MODEL.md#reusable-comparison-contract) cover isolated object-property fragments. The broader migration actions below require review.


Compare locked import closures and canonical graphs under the same compiler first. Then vary mappings or policies independently. Use the [comparison contract](FOUNDATIONAL-WORLD-MODEL.md#reusable-comparison-contract) to distinguish changed serialization from changed meaning. Preserve both contexts when equivalence is unresolved.

| Change | Review action |
| --- | --- |
| Added or removed ID | Check collisions and new matches. Investigate lost grounds. Absence supplies no negative assertion. |
| Deprecated, split, merged or replaced ID | Retain the historical ID. Review each replacement by release, role and scope before migration. |
| Changed label, definition or synonym | Check aliases, units, factors and interpretation even when logical triples match. |
| Modified relationship, restriction, domain, range, inverse or chain | Trace incoming uses, compare consequences and quarantine incompatible mappings. |
| Dependency, license or tool change | Rebuild affected views, check rights and compare with fixed-input controls. |

Maintain reverse links from artifact and expression through mapping, evidence, signed assertion, rule instance, justification and conclusion. Include shared origins and alternative routes. Apply the [change protocol](FOUNDATIONAL-WORLD-MODEL.md#gold-evaluation-and-reuse) to catch new joins and opposition without prior links. Report affected, unaffected and uncertain scope with reasons. Fall back to full rebuilding on uncertain coverage.

Full offline rebuilding is the reference. A future `build --incremental` must invalidate affected reuse, regenerate bindings and match the [equivalence checks](STORAGE-ARCHITECTURE.md#storage-boundary-and-equivalence) including conflicts, pending results and explanation dependencies. Reject divergence and retain both traces.

## Validation and manifest

The local manifest binds the verified lock, content lineage, Silver bytes, accounting, review index, compiler sources, package versions and runtime. Replay compares the complete deterministic manifest and independently rechecks content. Validation also runs the existing kernel suite. Reports and activation reasons are stored separately to keep run times out of build identity. Gold requirements below apply to future reasoning publication.


Check required signatures, ID collisions, circular support, incompatible values and regression replay under the [review process](STORAGE-ARCHITECTURE.md#collaborative-revision-and-release). Require complete pins and rights, verified bytes and import closure, deterministic compilation, accounted omissions, reversible IDs, eligible independent grounds where required, scoped rules, protected revision checks and complete opposition searches. Test withdrawal, alternative support, a new counterclaim, incompatible roles and unrelated controls. Withhold incomplete scopes. A conflict may be reported explicitly under policy. Record failures and dissent.

Seal a canonical immutable manifest containing schema, CC ID, parent or genesis, source lock digest, module recipes, all build and evaluation pins, evidence revision, scope, evaluation times, ID dictionary, artifact and index digests, judgment and justification roots, coverage and validation report digests. Bind reports to the candidate payload before hashing the final manifest to avoid circular references. Keep approval and event records keyed to the final digest. An experimental Silver-only manifest must declare its limited contents. Require a complete evaluated view for reasoning publication.

## Publication and recovery

The [local activation procedure](#activate-in-a-local-trial) handles experimental releases. The wider contract below describes future serving responsibilities. Local recovery relies on verified backups and compatible code.

Stage and read back all referenced objects. Check permissions, current revocations and authorization under the pinned policy. Commit the event and active pointer together conditional on the expected event ID, including on rollback. A stale writer must rebase and revalidate. Readers pin one verified baseline for the entire request. Expose baseline and freshness with the answer.

| Incident | Operator procedure and exit check |
| --- | --- |
| Interrupted transfer or build | Inspect `status`, then `resume <run-id>` under the same command prefix. Recheck input and checkpoint hashes. Restart invalid stages from verified inputs. Discard partial staging bytes only. |
| Invalid import, incompatible meaning or failed gate | Retain diagnostics and rejected candidate. Correct the lock or policy in a new run. Confirm the active event is intact. |
| Crash around activation or lost response | Look up the operation key in committed history. Return the existing receipt if present. Otherwise retry against the original predecessor after verification. Never infer success from staged files. |
| Defect after publication | Suspend affected answers. Inspect historical targets against current rights, corrections and revocations. Run `cc knowledge rollback <eligible-id> --expect <active-event>` with a reason. Verify the new event, reader switch and control queries. If none qualifies, return incomplete until a corrected successor passes. |
| Corrupt or missing object | Isolate the copy, restore from an independent backup, verify the manifest and replay before serving. If registry state is lost, restore its checkpoint and committed journal together and reconcile the last event before accepting writes. |
| Replay disagreement | Reconstruct original inputs, toolchain, policy, times and grants in an isolated authorized view. Compare digests and explanations. Preserve discrepancies and report unavailable inputs. Historical replay never activates a baseline. |

Locally, a single writer could use external immutable files, JSONL and a SQLite journal with backups. In distributed production, workers could stage partitions against one governed transactional registry and replicate immutable snapshots. Verify every required segment before switching a reader. Report incomplete on missing coverage or expired authorization. Isolate task and personal overlays per the [storage boundaries](STORAGE-ARCHITECTURE.md). Technology and freshness choices remain [open](OPEN-QUESTIONS.md#q-016--knowledge-operations).

## Implementation sequence

[Knowledge Pipeline Review](https://chatgpt.com/c/6b3725f5-031c-83e8-84ba-253b528c673d), December 31, 2026, proposed discovery, acquisition, full rebuilding, comparison, validation and activation in that order. [E-008](EXPERIMENTS.md#e-008-local-knowledge-lifecycle) exercised those stages locally. The [current task](STATUS.md) retains full rebuilding as the reference.

**Local limits.** The existing Bronze byte ceiling and Silver triple cap still apply. The adapter selects configured GitHub commit files. Attachments and other formats may be listed, with raw OBO bytes available for archival only. Larger files, automatic import search, signature verification, scheduled polling and selective recompilation need separate work. The current inventory stores normalized metadata. Independent publisher signatures, automatic policy approval and distributed recovery in the proposed contracts remain untested.

Only the exact reviewed E-007 entries get transitive review views. Other compilable files have unreviewed status and fail promotion. UO stays in source comparison. Full rebuilds require the recorded compiler and execution environment. Retain the matching checkout and dependency lock for historical runs. A local registry assumes one trusted operator and an intact database. Network shares and multi-host writers are outside the trial. See [Q-016](OPEN-QUESTIONS.md#q-016--knowledge-operations).
