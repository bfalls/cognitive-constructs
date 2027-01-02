# Cognitive kernel

The [axioms](AXIOMS.md) and [architecture](ARCHITECTURE.md) constrain this provisional design.

## First executable slice

Use Python 3.11+ standard library for this experiment. Frozen typed dataclasses, structural equality and unittest make it quick to inspect and change contracts without build dependencies. Explicit ordered rounds and immutable snapshots allow comparison with a future finite formal model. Python relies on runtime checks and full scans limit scale. Go offers static types and faster compiled execution with more work to isolate mutable slices. Rust offers stronger ownership checks at higher initial development cost. Reconsider after measuring larger cases. No proof or production storage choice follows from this trial.

### Executable scope

[Kernel](../src/kernel.py) uses one in-memory view per interpretation, clock and holder. A concept ID pins a predicate signature and permitted subject IDs inside that view. Roles fix argument order and units. Instants are exact integers and missing time means explicitly timeless here. Supply finite ground instances with guards on integer slots. Bind domain conversions and cross-time mappings before admission. The [score and probe fixtures](../experiments/fixtures.py) provide these rules, including comparison ranges in tenths of a degree. Arbitrary patterns, learned rule authorization, uncertain interval expansion and automatic identity resolution remain future work.

Create a Kernel with trusted Policy settings. Submit Evidence and Audit batches via revise with actor, expected tick and reason. Tick zero is the empty store. Each accepted event adds a snapshot, also on identical resubmission, with IDs deduplicated. The first snapshot containing a record fixes its recording tick. Evaluate returns A, R, C or U relative to the signed query or an incomplete answer. Read the returned snapshot’s trace from the target and opposite through support, warrants, premise references and evidence bundles. Select paths descending in depth to see finite witnesses. Compare adjacent history snapshots for changes. The full snapshot covers one authorized view. Returned dictionaries are detached copies.

The steward configures L0 rules and source permissions and can import attributed reports. The checker issues targeted audits, including reversals. Other actors submit as themselves or under explicit delegation. Caller authentication, signed checks, origin verification and calibration judgments are trusted inputs. L1 requires pairs of independent direct origins, L2 and private L3 require one. These thresholds cover roots. Rule authorization must separately justify any derived use. An optional Evidence.copied_from pins one earlier report of the identical signed claim within the view. Eligibility follows the whole declared chain, including withdrawal and restoration, while each submitter retains its source and permission checks. Active copies share the upstream origin. Without a link, reports sharing a configured origin cannot corroborate each other, but a targeted withdrawal still affects only the named report and its declared descendants. Undisclosed copying remains possible. Timed premises require an explicit transition to produce a timeless head.

The [stress evaluation](EXPERIMENTS.md#e-001-and-e-003-stress-evaluation) extends the original inspection budget. Trace.work now counts one unit per stored record including audits, emitted evidence bundle, supplied rule indexed, generated uniqueness rule and closure inspection across both passes. Trace.inspections retains the narrower scan count. Use work when setting an exact replay budget. Group L1 reports by origin before pairing and unique values by predicate, subject and instant before comparison. Direct routes merge at each pass’s fixed point. Input validation, sorting, premise length, history copies and explanation rendering remain outside this accounting. This limit bounds selected operations, not elapsed time or memory.

A retry after exhaustion must preserve actor, batch and settings except for a steward budget change.

A-000 is exercised through explicit uncertainty, evidence checks, discrepancy prompts and revisable explanations. Prompts are supplied per predicate. Investigation, interpreting reports and obtaining corrections still require an external caller. The [runs](EXPERIMENTS.md#execution-records) evaluate bounded contracts.

The [evaluation console](../README.md#try-your-own-evidence) starts with no observations. It supplies comparisons for each new score or reading and an alert rule per sample instant. It simulates trusted imports and checker actions locally. User-entered reasons stand in for external audits. Python is for evaluation only. Production technology will be evaluated separately.

### Declared dependence in E-003

The [consensus test](EXPERIMENTS.md#e-003-consensus-independence-test) extends the L1 root check. Source.upstream lists additional ultimate origin IDs in the same namespace as origin. For an original report use its origin plus those IDs. For a declared copy inherit the parent set and add the relay’s upstream IDs. The relay identity alone adds no observation. Only disjoint sets may form an L1 pair. Each skipped overlapping group pair costs one work unit. Report paths remain inspectable through the snapshot’s records, source configuration and checks. The support and warrant passes are unchanged.

Supply the full declared dependencies externally. Two separately named feeds can still share a hidden cause. For a late discovery the checker invalidates the misattributed record and the source submits a new linked ID. Reversing that audit can revive the earlier attribution. The console evaluates the latest view without a pinned tick so pending work stays visible. An incomplete explanation stops before traversing the historical trace.

### Proposed scientific interface

The [E-007 adapter](../experiments/e007/bridge.py) exercises a finite, explicitly admitted subclass fragment under one interpretation per view. External IRIs identify child subjects and parameterize parent predicates. Premises refer to release-specific evidence and applicable rule instances. [Observed coverage](E-007.md#e-007-initial-scientific-ingestion) is limited to this fragment. Typed instance assertions, property context and anonymous restrictions remain outside this bridge. Compare any future indexed evaluation with complete rebuilding over the same inputs. The [task controller](ACTIVE-KNOWLEDGE-ACQUISITION.md#responsibilities-above-the-kernel) would supply new evidence through authorized revisions. Incomplete work cannot license an answer from an older snapshot.

### Measurement evidence in the first slice

The [E-012 adapter](../src/metrology/evidence.py) submits scoped report and calibration claims to the existing finite kernel. A usable report requires a current witness and its applicable dependencies. Copies retain their parent. Joint support requires distinct declared origins and disjoint dependency routes. This policy cannot detect concealed dependence or establish statistical independence. Audits change eligibility at a revision while preserving earlier explanations. An unfinished search stays incomplete. Arithmetic consumes a separate [scientific license](FOUNDATIONAL-WORLD-MODEL.md#measurement-interpretation). These [bounded results](EXPERIMENTS.md#e-012-offline-results) leave the general evidence policy open.

## Provably correct cognitive constructs

A central inspiration is James Martin's book *System Design from Provably Correct Constructs: The Beginnings of True Software Engineering* (Prentice-Hall, ISBN 013881483X). Barnaby remembers owning the edition whose cover depicts a fantastical painting, as shown in the photograph shared during the original discussion.

The analogy is structured programming and formal verification: complex software can be composed from a small number of constructs with well-defined behavior. Sequence, selection, and iteration illustrate the broader structured programming principle. These should not be assumed to be Martin's exact catalog of constructs without examining the book itself.

Could a comparable foundation be established for cognition? If basic operations have precise semantics, their valid compositions may provide a basis for verifiable logical reasoning.

### Candidate cognitive primitives

These are exploratory candidates, not a proven minimal or complete set.

| Primitive | Intended function |
| --- | --- |
| Identify | Distinguish entities and recognize identity across observations. |
| Compare | Evaluate equality, difference, similarity, or ordering. |
| Associate | Propose or represent a relationship between entities or concepts. |
| Compose | Construct a higher-level concept or operation from existing components. |
| Infer | Derive a conclusion from premises under defined rules. |
| Validate | Check evidence, constraints, and logical compatibility. |
| Revise | Update beliefs and their dependencies when evidence changes. |

Other candidates include observation, quantity, time, space, persistence, change, causality, uncertainty, and action. Some may be representable as derived concepts rather than primitive operations. Distinguishing computational primitives, representational primitives, and learned concepts is itself an open design problem.

A possible cognitive kernel would be small, deterministic, and formally verifiable. It would define the semantics of core operations, enforce invariants, and support the composition of more complex operations.

Formal verification could establish that an inference follows from its premises under specified rules. It cannot by itself establish that the premises are true, that a sensory measurement is accurate, or that the specification adequately describes the world.

**Founding research question:** What is the smallest sufficient set of formally defined cognitive primitives from which increasingly sophisticated concepts and reasoning capabilities can develop through experience?

## Stage 2 representation and contracts

**Provisional design for Stage 3.** Based on sections 1–6 beginning with “Fundamental knowledge representation” in [Kernel Design and Cognitive Models](https://chatgpt.com/c/6b35f3f0-3384-83e8-8629-7d63c964e701). The terms below follow the project vocabulary. [D-003](DECISIONS.md#d-003--automated-learning-with-evidence-based-revision-protection) governs acquisition and protection. The [five axioms and policies](AXIOMS.md#provisional-evidence-acceptance-policies) are draft constraints for testing.

### Logical records

Give each addressable record a stable identity and an immutable version. References pin versions. Preserve origin, recording order and applicable access scope on supplied material. Distinguish unknown, inapplicable and explicitly unrestricted fields. Reject broken references and conflicting reuse of an identity/version. Replaying the same submission adds no support.

| Record | Minimum contents and reason for retaining the role |
| --- | --- |
| Concept | Identity, kind and interpretation or grounding reference. Entities, predicates and categories need reusable identities across label changes. A relation declares its argument roles and allowed types. |
| Proposition | Predicate, role-bound concept references or typed values with applicable units, explicit polarity and Context. Reuse identical interpreted content across reports. A report about P can reference P without asserting it. |
| Context | Domain, interpretation versions, applicable conditions such as location, shared or holder/conversation scope and target validity as defined below. Inline when unique. Shared conditions need consistent comparison across claims. |
| Source | Origin identity, kind and known upstream references. Separate the reporter from each report so reliability can vary by domain and change retrospectively. |
| Evidence | Source, original observation/report or reference, kind, observation and reporting times, interpretation assumptions, upstream evidence and proposed bearing on a scoped target (for, against or unresolved). Preserve even an ineligible report. A check includes its environment, coverage and result. |
| Rule | Typed premise patterns, conditions, conclusion pattern, applicability including time mapping, inference mode and basis for use. Distinguish supplied commitments from learned rules requiring justification. A rule can be challenged by reference to its version. |
| Justification | One route to a target via evidence, assumptions, premise judgments, rule and bindings as applicable, with conditions and policy versions. Keep alternatives separate so one withdrawal need not remove a conclusion. Can be generated on demand if reproducible. |
| Revision | Ordered change with actor, authority basis, cause, old/new references, affected scope, evaluation time, policy and before/after judgments with their justification references. Enables audit and compensating changes. Initial acquisition has an empty prior state. |

All eight roles serve distinct purposes. Only Concept and Proposition need stand-alone identities in a simple ground expression. Context can be a value, Source a reusable reference, and Revision a change entry. Represent challenges to evidence or rules as propositions about their references. Use typed values, role bindings and versioned evaluation settings (policies, grants, classifications, limits) without adding a general edge record or a belief table. A policy change must itself pass the existing governance checks. Record supplied assumptions explicitly, including which commitments are active. A proposed rule cannot activate itself.

### Computed judgment

Evaluate a proposition in an authorized view at a target time using a specified recorded snapshot, evaluation time and configuration. Preserve the original snapshot and settings for replay. For example, two probes can each justify a report about their own reading. Comparing sample temperatures also requires compatible placement, units, calibration and observation times.

1. Resolve identity and applicability (A-001). Return unresolved interpretation or overlap explicitly. A personal assertion about P can support “holder reports P” within scope. Shared derivations must have a sufficient shared basis. Restrict explanations and history to permitted dependencies.
2. Qualify each route under source, domain, evidence type and reliability policies (A-002, EP-001/002). Record exclusions, deferred checks and shared origins. Unknown independence cannot satisfy an independence requirement. Eligible inherited claims may pass automatically. Require a finite grounding path for each accepted deduction, preserving all required premises and rule conditions (A-003).
3. Compute qualifying support for P and its explicit opposite independently (A-004). Neither gives unknown, one side alone permits provisional acceptance of that side if sufficient, otherwise unknown. Both retain conflict and suspend unresolved material disputes (EP-003/005). Resolve incompatible positive values such as two scores via an explicit scoped uniqueness constraint before treating one as opposition. Missing evidence supplies no negative premise without a justified completeness rule.
4. Return evidence configuration, judgment and reasons separately from overlapping categories, protection assignments, temporal coverage, provenance and authorized scope. Record checks performed and their limits. A successful task check covers only its tested conditions. Recompute on relevant changes (A-005, EP-004). Historical judgment snapshots serve audit only.

### Candidate operation contracts

All operations take a fixed visible snapshot, versioned settings, explicit scope, times and deterministic work bounds. Return the result with the references and checks used, including relevant failed conditions. Identical ordered inputs and settings yield equivalent results and traces with stable tie ordering. No implicit clock, randomness or retrieval. Malformed input, denied access and unsupported operations give distinct errors without mutation. Valid but ambiguous inputs retain alternatives. Exhausted work returns incomplete with pending dependencies and cannot certify acceptance or absence. Only Revise publishes changes.

| Operation and responsibility | Required inputs and successful result | Invariant, uncertainty and composition |
| --- | --- | --- |
| Identify — resolve a referent | Typed reference or descriptor and permitted identity criteria → unique matching Concept version or candidates with matching grounds | Never merge by label. No match leaves a new candidate for explicit registration, ties remain ambiguous. Use Compare on distinguishing attributes before Associate. |
| Compare — test a declared relation | Two identified terms and applicable comparator → equality, difference or order with comparison basis | Preserve operand order and referenced unit conversions. Incompatible bases give incomparable, missing precision may leave order unknown. Supply conditions to Identify or Infer. |
| Associate — express a relation | Resolved predicate and arguments matching its signature, polarity and Context → candidate Proposition with input references | Preserve roles and scope. Reject wrong arity or types, defer unresolved identity. Co-occurrence alone gives no warrant. Pass to Compose or Validate. |
| Compose — build a structured whole | Declared constructor and compatible named components → structured term or rule candidate retaining component versions and bindings | Preserve grouping, repeated roles and assumptions. Reject unbound required roles or invalid nesting, carry unresolved conditions forward. Associate can supply parts. Validate before use. |
| Infer — apply a rule | Applicable Rule, matching premises and substitutions satisfying guards → scoped conclusion and Justification for each valid application | Preserve temporal relations and premise grounds. Failed match yields no application. Unsupported premises permit only conditional output, unresolved guards defer. Use Compare for guards and Validate for warrant. |
| Validate — determine warrant | Well-formed target, available routes, challenges and applicable policies → computed judgment above with sufficient and excluded grounds | Check rule authority and noncircular support. Missing policy defers acceptance. Conflict stays local. Consume Infer results and supply dependency changes to Revise. |
| Revise — apply a justified change | Authorized proposal, cause, expected snapshot and affected dependencies → new snapshot and Revision after reevaluation | Guard against stale writes. Recheck changed inputs, opposing routes, newly matching rules and transitive dependents via Infer and Validate. Preserve alternate grounds. Suspend or withdraw when warranted. On incomplete processing publish no partial change and flag pending impact on reads. |

Compare and structured construction are possible base operations. Identify may reduce to comparison and lookup, Associate to a restricted Compose, and Infer to matching and construction. Validate and Revise coordinate multiple checks. Test reductions against observable outputs, explanations and failure cases before claiming minimality. Rule matching, dependency traversal and authorization are required capabilities even if implemented outside the seven candidates.

### Public interface

The [architecture](ARCHITECTURE.md#candidate-architecture) assigns responsibilities. These proposed requests expose tasks over local structured data. No runtime LLM, NLP, network or external service is required. The caller supplies an authenticated scope and explicit evaluation settings. Apply read and write permissions separately.

- **Acquire** an ordered batch of concepts, contexts, sources, reports, propositions and proposed rules against an expected snapshot. Resolve references across the batch, validate shape and permissions atomically, then use Revise for admission. Return snapshot, per-item identities, eligibility and judgments or deferrals. A well-formed unverified report can be retained automatically.
- **Evaluate** a scoped proposition and return its judgment with a trace reference. **Infer** via an optional bounded goal request on Evaluate, returning matching conclusions, conditional routes and completeness within the declared bounds. Both are read-only.
- **Explain** a result or revision reference at its original snapshot. Return accessible dependencies, counterevidence, policy checks and change reasons. Report unavailable history explicitly.
- **Revise** a referenced input or setting with expected snapshot, reason and supporting material. Return the change and affected judgments or a refusal. Use a new compensating revision for reversal and evaluate surviving evidence again. Feedback alone can enter through Acquire.

### Storage tradeoffs

The [adapter contract](STORAGE-ARCHITECTURE.md#storage-boundary-and-equivalence) uses full in-memory rebuilding as the comparison baseline. A proposed SQLite adapter could test atomic restart and replay. Readable JSON fixtures and ordered JSONL batches require explicit identity, boundaries and temporal interpretation. Preserve alternative grounded paths and check cycle withdrawal after reload. The current inspection budget still excludes snapshot copying and validation.

## Time in knowledge representation

**Status: Provisional specification proposal.** Treat time as a first-class component of represented claims, evidence, queries, and justifications. This does not select a temporal logic, storage schema, timestamp format, or new cognitive primitive. It elaborates the [temporal implications of the five axioms](AXIOMS.md#temporal-implications-of-a-001-through-a-005).

| Time concept | Proposed meaning |
| --- | --- |
| Observation time | When a source measured or witnessed the relevant event or state; it may itself be uncertain or span a period. |
| Reporting time | When the source issued the report about that observation or claim. |
| Recording time | When the engine ingested or stored that report; delayed arrival need not imply a recent observation. |
| Validity interval | The time or interval over which a proposition is asserted or justified to apply in its domain. It is not the period for which the engine has stored or accepted it, nor a guarantee that the assertion is true. |
| Evaluation time | When the engine evaluates a claim or query using a specified evidence state. The query's target time can be earlier, later, or the same time; it must be represented separately. |

These concepts may coincide but must not be silently substituted for one another. Preserve the time basis, precision, and known ordering of events; match minutes, wall-clock times, and uncertain timestamps cannot be compared without an explicit interpretation. A query such as “what was the score at minute 10?” must be distinguished from “what did the engine believe then?” The latter also requires the judgment history and evidence available at the earlier evaluation time.

### Proposition scope and interval knowledge

- **Atemporal propositions:** Intended to hold independently of changing world states within explicit definitions or assumptions, such as a mathematical relation. Their evidence and acceptance history still have times. Do not infer timelessness simply because a timestamp is absent.
- **Historical propositions:** Refer to a specified past event, instant, or interval. They can be evaluated again later and corrected without being reinterpreted as present-state assertions.
- **Time-dependent propositions:** Describe changing states, such as a match score. They need a temporal scope for an answer to be meaningful. A time-dependent claim can also be historical when queried about the past; these labels are not mutually exclusive types.

Support known, unknown, and partially established validity intervals. Distinguish an established instant or bounded interval from unknown scope, an uncertain boundary, a known start with an unknown end, or bounds that constrain but do not determine an interval. Unknown endpoints do not mean unbounded validity, and two point observations alone do not establish continuous validity between them. An explicitly asserted unbounded interval is a separate claim requiring justification. Endpoint inclusion, temporal precision, and overlap rules remain [open specification questions](OPEN-QUESTIONS.md#q-003--context-interpretation-and-explicit-negation).

### Freshness, inference, and revision

The latest recorded or observed value is not automatically the current value. At a query's target time, require relevant support or an explicit, scoped persistence assumption; otherwise allow “current state unknown” while retaining “last observed value at time t.” Freshness measures evidence age and relevance, not truth by itself. A persistence rule must identify its domain, conditions, validity horizon if any, and grounds for withdrawal; no universal expiry or default persistence policy is selected.

Derived conclusions must retain the temporal conditions of their premises and rules, including any assumed persistence. Simultaneous premises require justified temporal overlap; rules about transitions or earlier/later events must retain those relationships instead of merely intersecting all premise intervals. Reevaluation must follow affected temporal dependencies when evidence, interval boundaries, or persistence assumptions change.

Treat real changes, delayed evidence, and corrections as distinct events. New evidence can refine a past validity interval without proving that the earlier state was wrong. A correction can instead withdraw support for a historical belief. Preserve unaffected historical claims, independently supported conclusions, and the audit trail of previous judgments. Reporting or arrival order must not replace the represented event chronology; whether all arrival orders should converge to the same final judgments remains open in [Q-005](OPEN-QUESTIONS.md#q-005--revision-cycles-and-reproducibility).

## Domain-independent mechanisms and acquired capabilities

**Status: Provisional proposal.** The kernel supplies general operations and checks; domain knowledge, linguistic mappings, programming rules, and reusable solutions should be represented as acquired content where feasible. The [four development layers](ARCHITECTURE.md#cognitive-development-and-knowledge-acquisition) do not establish which operations must be innate. Keep that boundary explicit so a supplied solver or hidden teacher cannot be mistaken for independent learning.

Observation adapters and domain tools supply inputs and measurable outcomes. A compiler, test runner, perception system, or teacher is not itself evidence that the kernel has acquired the concepts those tools already encode. Record their contribution and test what the kernel can explain, reuse, and revise independently. The [software-engineering experiment](EXPERIMENTS.md#e-006--software-engineering-as-a-learning-domain) is a candidate test of this boundary, not an approved implementation plan.

## Creativity as a capability to investigate

**Status: Hypothesis, not an established capability or an added primitive.** Investigate whether composition, analogy, abstraction, hypothetical reasoning, and evaluation can produce useful novel solutions. Generating combinations is insufficient: candidates must be assessed for relevance, originality relative to the learner's prior knowledge, feasibility, and performance on the stated task. Deterministic search does not by itself establish or exclude creativity.

Creativity may emerge from existing mechanisms, but the required representations, search strategy, and evaluation budget are unresolved. See [creative generalization questions](OPEN-QUESTIONS.md#q-010--creativity-and-long-term-capability) and the candidate extensions in [experiments](EXPERIMENTS.md#creativity-and-transfer-evaluation).

## Evidence evaluation and protected revision contracts

[D-003](DECISIONS.md#d-003--automated-learning-with-evidence-based-revision-protection) establishes requirements for automated learning, differentiated evaluation/protection, and knowledge integrity. The following operational contract requirements are elaborated above and are partially exercised by the fixtures; they do not select representations, schemas, or implementation technologies.

- Keep a reported assertion, admitted evidence, provisional acceptance, and a validated task result distinguishable. Evaluate under [EP-001–EP-005](AXIOMS.md#provisional-evidence-acceptance-policies), recording the applied policy and its assumptions so acceptance can be explained and reevaluated.
- Retain relevant category memberships, source and domain context, personal/conversation scope, protection assignment, independent and shared support, and [temporal conditions](#time-in-knowledge-representation). Missing classification or reliability is not permission to invent it.
- Check access authorization separately from evidence sufficiency. Route a proposed foundational change through explicit authorization; do not allow a conversation, definition edit, or source-policy update to bypass the relevant protection and evidence checks.
- On feedback or changed support, investigate the discrepancy and allow full rechecking but change only affected beliefs, rules, and transitive dependents, preserving valid historical claims and alternate justifications. Governed rules remain subject to their authorization requirements as well as evidence evaluation.
- Record significant changes with their cause, prior and resulting judgments, support, policy, scope, temporal applicability, and affected dependencies. Support auditable reversal rather than deleting history; reversal of a store change is not proof that the restored claim is true.
- Support both automated acquisition and deeper verification on demand. Learning from failures should retain reusable concepts and rules with scoped justification and held-out evaluation, not merely corrected outputs.

The canonical category and level descriptions are in [architecture](ARCHITECTURE.md#knowledge-protection-and-epistemic-integrity). Exact acceptance results, transition rules, authorization boundaries, and safe handling of incomplete evaluation remain open. Define testable contracts using the [E-001, E-003, and E-005 coverage](EXPERIMENTS.md#trust-and-continuous-learning-test-coverage) before implementing them.

## Stage 3 Minimal Cognitive Kernel Specification

**Provisional reference semantics.** Elaborates the Stage 2 records and seven operations using the [Stage 3 discussion](https://chatgpt.com/c/6b35f3f0-3384-83e8-8629-7d63c964e701) and [bounded fixtures](EXPERIMENTS.md#stage-3-fixtures). [A-000](AXIOMS.md#a-000--objective-reality-and-truth-seeking) and D-003 govern the goals. The two passes below are a proposed resolution of circular acceptance.

### Finite inference and time

Freeze a single authorized Stage 2 view including policy, active inputs, target domain and finite typed constants. A literal is a fully interpreted proposition with either sign. Match argument roles, versions, scope and context exactly. Absence never implies negation. Use only versioned, enabled conjunctions of signed premises with one signed head. Bind every variable from a premise over the finite domain. Permit total equality and order comparisons on compatible bound values. Forbid default negation, contraposition, new terms and rule generation. Reject unsupported rule forms. Learned rule use requires a separate signed warrant premise plus permission to apply that version. Only independently configured rules can omit that premise.

Use explicit timeless facts or enumerated instants on one declared clock per comparison. Expand definite interval coverage over these instants with stated endpoints. Defer uncertain matches and disclose them. Require equal times by default for timed premises and head. Allow explicit ordered time pairs or listed persistence links with their own premises and validity checks. A different instant supplies no opposition. For a declared single-valued field, ground a rule from each value to explicit denial of every distinct candidate at the same key and instant. Include query values in the finite comparison domain. No converse inference from denial.

### Complete recomputation

1. **Freeze eligibility.** Apply current grants, scope, identity, interpretation, time, active status, source/domain whitelist, kind, calibration, validity and declared origin checks to each report. Retain excluded reports and reasons. Apply pinned, scoped invalidations from independently authorized checks before forming roots. These checks use input records and fixed policy only. A challenge computed by inference requires a subsequent reviewed event. No judgment may configure its own evaluation.
2. **Form roots.** Group eligible evidence by exact signed target. Apply the fixture’s sufficient bundles separately to each sign. Enumerate all minimal passing groups, counting distinct verified independent origins only where required. Copies share roots. Missing independence cannot fill a required slot. Keep insufficient groups visible. Missing policy defers. In this fragment only sufficient groups contribute qualifying support. An eligible material challenge must meet the configured support test to block acceptance.
3. **Compute support S.** Start with all sufficient roots and explicit active assumptions. In simultaneous rounds add every head whose guards pass and whose signed premises all occur in the previous set. Stop at no additions. Record every enabled ground application over final S once, including alternative routes and cyclic edges. These edges describe conditional support even through disputes.
4. **Compute warranted literals W.** Freeze S. Exclude every literal whose opposite occurs in S from both seeds and possible heads. Start again with remaining roots and repeat the same closure using only premises in W. Preserve all passing routes. A first-entry witness uses strictly earlier rounds for every premise. Explain back edges by reference only. Neither an old judgment nor a loop is a seed.
5. **Judge P.** Read the pair P and explicit ¬P in S. Neither gives unknown, both give conflicted with judgment suspended. With one side alone, accept P provisionally for positive W membership or reject P provisionally for negative W membership. Otherwise return unknown with the blocked route. Thus even conditional opposition through a disputed premise conservatively blocks the opposite. An unaffected route can rescue a blocked deduction when its own head has no opposition. There is no inference from conflict itself.

Both passes add at most the number of possible signed atoms each. Finite grounding and deduplicated applications bound even recursive rules. Simultaneous monotone growth from fixed seeds yields the least closure in each pass regardless of enumeration. Never alternate conflict removal and reacceptance. For example, with root P and P implying ¬P, S contains both and W contains neither. Removing the root empties both. A work limit before completion returns incomplete with pending checks, never a settled unknown.

### Revision and explanation

Acquire admits challenges under submission rights even against protected knowledge. Apply existing grants to every proposed edit before evaluation. Require explicit foundational authorization for L0 commitments, policies, governed rules and equivalent changes through definitions or grants. L1 uses the fixture challenge policy symmetrically. L2 uses ordinary checks. L3 stays holder-local. Deny unauthorized batches atomically. An authorized unsupported assertion supplies no automatic warrant.

On every admitted change rebuild both sets from scratch across the view, including new matches, opposing signs, prior absences, alternate paths and downstream effects. Compare judgments and routes even when the label survives. Publish together through Stage 2 Revise after checking the expected snapshot again. On exhaustion retain the last published snapshot marked historical for pending work, conservatively flag the entire view pending and retry from inputs. A compensating event restores inputs subject to current checks. Any later incremental method must match this reference.

Explain in stable identity/version order with signed query, scope, snapshot, target and evaluation times, policy versions, eligibility decisions, origins, both support sets, rule bindings and comparisons, W witnesses, blocked alternatives, judgment and pending work. Include before/after dependencies and cause on revision. Preserve access restrictions. For unresolved discrepancies identify a check that could discriminate between alternatives. How to discover hidden coordination, set real measurement tolerances or choose checks autonomously remains open.
