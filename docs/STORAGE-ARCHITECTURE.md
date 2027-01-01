# Storage architecture and scalability

**Authoritative working specification for storage. Proposed and unbenchmarked.** The current [in-memory evaluator](COGNITIVE-KERNEL.md#first-executable-slice) remains the finite reference. Production selection is open. This specification governs how to assess future alternatives. The [Foundational World Model](FOUNDATIONAL-WORLD-MODEL.md) owns scientific interpretation and [E-007](E-007.md#e-007-initial-ingestion-and-evaluation) retains its existing scope.

**Owner’s vision.** In [Kernel Design and Cognitive Models](https://chatgpt.com/c/6b35f3f0-3384-83e8-8629-7d63c964e701), the owner welcomed SQLite for experimentation, asked about production alternatives and envisioned a single shared project open to specialists and potentially the public. Fast reads during complex questions were a priority. The subsequent response proposed publishing one governed baseline to many reasoning instances. The owner left the timing and participation model open. The separation, candidates and targets below are proposals. [D-005](DECISIONS.md#d-005--foundational-world-model-research) authorizes research into the model and compilation. It leaves database selection open.

The [local research registry](KNOWLEDGE-OPERATIONS.md#normal-operation) uses one SQLite event history and immutable digest files. It serves experimental Silver only. [E-008](EXPERIMENTS.md#e-008-local-knowledge-lifecycle) exercised predecessor checks and local replay. Shared deployment and the performance study remain proposals.

## What each store owns

A published release should answer “which knowledge did this evaluator use?” A transaction history should answer “who changed its grounds, why and with what authority?” They have different workloads.

| Responsibility | Proposed contents and write boundary |
| --- | --- |
| Bronze artifacts | Preserve immutable publisher bytes and pinned dependencies under the [acquisition contract](FOUNDATIONAL-WORLD-MODEL.md#bronze-acquisition). Identify a byte range, graph expression or record within a specific artifact. Check access and redistribution rights before replication. |
| Silver records | Keep canonical signed claims, evidence, source locations, mappings, deferred constructs and origin dependencies under the [compilation contract](FOUNDATIONAL-WORLD-MODEL.md#silver-compilation). A new mapping creates a new build. Preserve the prior interpretation. |
| Authoritative transactional repository | Own stable IDs, admitted Silver references, submissions, scope and grants, rule and policy versions, audits, judgments at a revision and publication history. Atomically record a change, its grounds and expected predecessor. Reject stale writes. Preserve unsuccessful challenges and disposition where permitted. |
| Gold snapshots | Compile a frozen, authorized revision into independently verifiable release files, dictionaries, graph indexes, evaluated judgments and reusable justification routes. Regenerate derived data from pinned inputs. See the [Gold contract](FOUNDATIONAL-WORLD-MODEL.md#gold-evaluation-and-reuse). |
| Distributed readers | Pin one verified release per evaluation. Load a bounded working graph and return a judgment and explanation tied to the release. Submit corrections through review. Keep local changes out of the published snapshot. |
| Personal and task views | Isolate each holder’s inputs, temporary research, learned preferences, proposed actions and private traces. Use authorized local additions over the pinned baseline. Key caches by view and permissions. Follow the [knowledge lifecycle](ACTIVE-KNOWLEDGE-ACQUISITION.md#knowledge-lifecycle) for expiry and promotion. |

For example, a shared assertion P and a private challenge to P may suspend the holder’s judgment. The shared judgment stays scoped to shared evidence. Never reuse the holder’s result, counts or dependency references in another view. Publishing an authorized abstraction requires a separately justified contribution with permitted provenance.

### Scientific Silver extension

The local [E-011 build](EXPERIMENTS.md#e-011-offline-release-check) exercises the [boundary](FOUNDATIONAL-WORLD-MODEL.md#reusable-scientific-records). Its extended lock names the original two-core lock, publisher catalog and one immutable historical unit projection. A single parent-linked manifest retains the existing core stream and adds a scientific object and statement references. The same dependency index covers both. Immutable objects deduplicate across dates. A complete offline replay must reconstruct the full manifest even when the core stream is unchanged.

The prototype loads a whole scientific view for local reads. Proofs use release-specific role and grant IDs and include their source witnesses. Current readers check the event on access. Event-specific readers carry a historical marker. Those controls demonstrate safe scoped reuse in a single registry. Gold, serving indexes and selective rebuilds still require independent evaluation.

## Collaborative revision and release

Preserve [A-000](AXIOMS.md#a-000--objective-reality-and-truth-seeking) and [D-003](DECISIONS.md#d-003--automated-learning-with-evidence-based-revision-protection). Consensus describes agreement. Authorization determines who may review, merge or publish. Evidential justification determines which claims qualify under a policy. A credential can grant domain review rights. Neither a signature nor a unanimous vote establishes objective truth.

1. **Propose.** Accept a scientific release, expert correction or potentially a public submission as a versioned change against a named baseline. Record authorship, affected claims, conditions, evidence for and against, upstream inputs, rights and reason. Preserve withdrawn and superseded IDs.
2. **Review.** Check interpretation, domain, time, independence, applicability and credible challenges. Apply protection requirements and record dissent. Qualifying imports may use automated review under D-003. Reserve privileged changes for authorized reviewers. Challenges to established knowledge must remain admissible.
3. **Validate.** Apply the [candidate gates](KNOWLEDGE-OPERATIONS.md#validation-and-manifest) before promotion. Attach the review disposition and any dissent to the revision.
4. **Record.** Bind the approved changes, actor, review basis, predecessor, evaluation settings and dependency changes in a transaction. Revalidate if the predecessor changed during review. Keep a distinct history of accepted repository changes and reader-visible releases.
5. **Release.** The [publication and recovery runbook](KNOWLEDGE-OPERATIONS.md#publication-and-recovery) owns staging, activation, rollback and historical replay. Keep the transactional revision and the reader-visible publication event distinct.

One logical baseline can have many replicas at different release positions. Return the release ID and freshness basis with each result. Check whether divergence arises from snapshot, time, scope, overlays, rules, evidence or work bounds before comparing judgments.

## Storage boundary and equivalence

Keep the reference kernel free of database APIs. A future adapter would expose these logical operations over the [existing contracts](COGNITIVE-KERNEL.md#public-interface).

- Open a pinned authorized view by revision, policy, target and evaluation times. Resolve stable IDs and interpretation versions. Distinguish unavailable history, denied access and ambiguous identity.
- Enumerate applicable signed claims, constraints, rules, alternative values, origins, exclusions and dependency routes in stable order. Expose the coverage boundary and outstanding work on every partial read.
- Apply an ordered, authorized batch against an expected revision atomically. Replaying the same IDs cannot create corroboration. Return historical references and pending status on exhaustion.
- Resolve an explanation at its original revision, including the exact rule instances, premise signs, evidence bundles, provenance, audits and blocked paths. Preserve identifiers through compaction and restart.

Compare three proposed paths: in-memory full rebuilding as the oracle for bounded semantics, experimental SQLite persistence feeding the same evaluation, then optimized readers over compiled snapshots. Test the same logical inputs, policies, history, grants and budgets. Normalize physical IDs and route order before comparison. Require matching support, opposition, warrants, signed judgments, eligibility reasons and justification dependencies, including alternate paths. Equivalent labels with different grounds fail. When the reference is incomplete, verify the pending behavior separately. Use a higher-limit complete control for inspecting the missing dependencies. A faster backend must not silently grant more logical work under an identical bound.

## Read optimization contract

1. Map versioned external identities to dense integer IDs with a reversible dictionary per snapshot. Build forward and reverse adjacency by relation and scope. Preserve edge IDs, polarity, conditions, time and provenance through side tables. Reject cross-version integer joins.
2. Start with the interpreted query and its opposite. Expand backward through premise patterns and sideways to incompatible values and challenges. Include alternate support, upstream exclusions, applicability, hidden blockers and cycles. Keep the working graph bounded. If relevance cannot be certified, widen retrieval, invoke full evaluation within limits or return incomplete. A complete search yielding no warrant can return unknown.
3. Reuse an explanation only while its grounded premises, interpretation, policy, scope, time and opposing search coverage remain valid. Track reverse dependencies and potential new matches. Invalidate before reuse and reevaluate affected claims through both passes. A newly discovered common origin may remove an otherwise valid evidence pair.
4. Parallelize independent requests or partitions with established independence. Merge synchronous rounds in stable identity order with deterministic work charging. Freeze all conditional support before computing warrants. Do not allow scheduling, cache hits, traversal direction or early positive hits to choose the outcome.

**Failure fixture.** Suppose two sources support P and a later audit links them to one observation. A positive-only index might return the earlier protected judgment. Require the same loss of support as the [E-003 independence controls](EXPERIMENTS.md#e-003-consensus-independence-test). Add eligible opposition outside the first results page. Missing that opposition is a correctness failure even if lookup meets its latency target. With interrupted retrieval withhold a settled answer.

## Candidate technologies and references

The discussion favored investigating PostgreSQL for writes and compact graph structures for reads. Each candidate addresses a separate cost. Compare combinations only where warranted by workload measurements.

| Candidate and reference | Proposed responsibility and advantage | Limitation to measure or control |
| --- | --- | --- |
| [SQLite](https://sqlite.org/whentouse.html) | Local transactions, indexed lookup, restart and replay with a small embedded footprint. | One writer at a time per database. Measure lock contention and reconstruction cost. |
| PostgreSQL [transactions](https://www.postgresql.org/docs/current/tutorial-transactions.html) and [standbys](https://www.postgresql.org/docs/current/warm-standby.html) | Governed records, concurrent contributions and review history, potentially read-only replicas. | Replication lag and operational costs. A standby alone cannot certify the selected Gold release. |
| [Apache Parquet](https://parquet.apache.org/docs/overview/) | Compressed columnar Silver batches, projections and rebuild scans. | Point changes, adjacency and cross-file publication require additional mechanisms. |
| [QLever](https://github.com/ad-freiburg/qlever) | Explore scientific RDF and SPARQL joins. Compare with [published SPARQL and text research](https://ad-publications.informatik.uni-freiburg.de/CIKM_qlever_BB_2017.pdf) and [Wikimedia’s migration work](https://www.mediawiki.org/wiki/Wikidata_Platform). | Measure ingestion, missing provenance and query coverage. Triple counts and query throughput cannot predict end-to-end judgment costs. |
| [RocksDB](https://github.com/facebook/rocksdb/wiki/RocksDB-Overview) | Embedded key-value access to specialized local posting lists and dependency indexes. | Account for compaction, write amplification, cache competition and synchronization with snapshot versions. |
| [Memory mapping](https://man7.org/linux/man-pages/man2/mmap.2.html) | Map immutable graph segments read-only to allow operating-system paging and local page sharing. | Cold faults, random reads and lifetime of old mappings during rollover. Keep files intact until readers release them. |
| [Compressed Sparse Row](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html) | Use offsets per subject into contiguous neighbor arrays. Build a transpose for incoming edges. | Structural edits can require rebuilding. A Boolean cell can erase multiple grounds. Keep every assertion reference and measure reverse-index space. |
| [Versioned object storage](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html) | Address Bronze artifacts and Gold segments by manifest and version, share large releases and retain previous objects. | Transfer latency, egress, deletion controls and storage growth. Versioning alone cannot enforce immutability or publish a coherent collection atomically. |

### Lessons from the first ingestion trial

Use the [E-007 edge counts](E-007.md#e-007-initial-scientific-ingestion) as a compaction control. Keep the source-to-assertion mapping many-to-one. Each anonymous reference needs its own graph scope. Role and release must survive ID compaction even for identical labels. A hash of a rendered term may change when the parser changes. Require an explicit migration check before reusing evidence IDs across compiler profiles.

The trial used a ground rule set larger than its admitted evidence set. An edge insertion outside the original binding domain can require new joins. Future readers must compare regenerated bindings, opposing paths, alternative grounds and withdrawal behavior before reusing prior explanations. The current inspection count excludes canonicalization and grounding. Report these costs separately. The two JSONL files tested interchange determinism only. The storage benchmark remains unrun.

### Inspection boundary exercised in E-007

The [developer inspector](../experiments/inspector/README.md) reads immutable, disposable SQLite projections through a bounded provider. The scientific builder relies on the small in-memory reference. The synthetic writer generates adjacency pressure independently. [Browser measurements](E-007.md#e-007-source-comparison-and-inspection) concern only the display path. A partial neighborhood never certifies retrieval coverage for inference. An eventual large scientific exporter must stream authorized revision records and complete evaluation witnesses without materializing the entire release inside the trial adapter.

## Proposed evaluation

**Unrun engineering hypotheses.** No production choice, timing guarantee or validated capacity follows from these targets. [E-007](E-007.md#e-007-initial-ingestion-and-evaluation) retains its existing progression. The following scalability study would use its validated outputs later.

| Operation | Provisional elapsed target |
| --- | ---: |
| Indexed concept lookup by resolved ID | < 1 ms |
| Simple relationship query with context | < 10 ms |
| Basic bounded deduction with grounds | < 100 ms |
| Complex bounded reasoning with counterevidence and explanation | < 1 second where feasible |

**Scale.** Initial scalability benchmark: 1 million concepts. Longer-term benchmark: 1 billion assertions. Count concepts, signed assertions, observations, active rules, unique origins, generated applications, explanation routes and revisions separately. Record real versus generated content and distribution of degree, conflicting values, shared evidence and path lengths.

**Protocol.** Freeze hardware, storage, versions, dataset digest, views, query mix, access scope, limits, concurrency, percentiles for gating and stopping criteria in the [experiment register](EXPERIMENTS.md#execution-records) before running. Start with a tractable reference subset. Use independent held-out cases for larger graphs where complete rebuilding is infeasible. Report the coverage of those comparisons.

- Exercise identifier lookup, inverse traversal, multi-hop classification, opposed measurements, copied sources, shared-premise withdrawal, alternate routes, historical correction, unseen unique values, scope separation and explanation replay. Include copied floods, high-degree hubs and partial snapshot failures.
- Separate cold starts with documented cache conditions from warm repeated requests. Compare single readers with concurrent mixed questions during staged publication, interrupted activation and rollback. Time from request to judgment plus inspectable explanation. Separate retrieval, evaluation and trace costs and report network overhead independently.
- Report p50, p95 and p99 latency per workload, completed requests per second, peak and resident memory, mapped and on-disk bytes, page faults and cache hits. Record build time, write volume, revision latency, invalidation fan-out, rollback cost and time until readers see a corrected judgment. Count timeouts and incomplete responses in the workload.
- Require zero unexplained semantic differences on completed comparisons, zero stale or private answers and zero false completions. Inspect justification identity and counterevidence coverage. Reject a speedup that changes a supported answer, suppresses a conflict or hides exhaustion.

