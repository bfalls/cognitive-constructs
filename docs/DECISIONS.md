# Decisions

Record accepted choices that affect future research or implementation, with enough rationale to explain their consequences. Keep proposals in their working documents and [open questions](OPEN-QUESTIONS.md).

## D-002 — Adopt repository-based documentation

- **Date:** 2026-12-30.
- **Status:** Accepted.
- **Decision:** `bfalls/cognitive-constructs` is the single authoritative source for project documentation. Use the [README](../README.md) as the entry point and maintain one working document per topic.
- **Rationale:** Keep research, decisions, experiments, status, and implementation together in a version-controlled repository without parallel documentation sources.

## D-003 — Automated learning with evidence-based revision protection

- **Recorded:** 2026-12-31.
- **Status:** Accepted architectural direction; not experimentally validated.
- **Decision:** Support rapid automated acquisition of inherited knowledge and continuous learning from the beginning, without requiring human approval of each fact. Acquired claims may be provisionally accepted under explicit evidence policies and must remain traceable, challengeable, and revisable. Human corrections initiate evaluation rather than overriding beliefs unconditionally.
- **Evaluation and protection:** Different knowledge categories require appropriate evaluation and revision policies. Provide differing revision protection, separate access authorization from evidential justification, isolate personal/conversational beliefs from shared empirical knowledge, and protect foundational commitments from unauthorized change. Require knowledge integrity, poisoning resistance, and auditable, reversible significant revisions without making empirical beliefs permanently immutable.
- **Rationale:** Avoid a human-validation bottleneck while preventing persuasion, repetition, terminology changes, or operator authority from substituting for evidence. Strong existing justification warrants a rigorous evidential challenge, while legitimate counterevidence must remain capable of overturning it.
- **Scope:** The category list, L0–L3 scheme, EP-001–EP-005, learning-cycle steps, reliability mechanisms, and technical safeguards remain provisional. No axiom set, implementation technology, or domain-specific ideological commitment is adopted. See [architecture](ARCHITECTURE.md#automated-acquisition-and-continuous-learning), [policy drafts](AXIOMS.md#provisional-evidence-acceptance-policies), and [open questions](OPEN-QUESTIONS.md#q-011--revision-protection-and-knowledge-integrity).
- **Provenance:** Owner agreement to knowledge categories, protection levels, and the preceding proposals in [Kernel Design and Cognitive Models](https://chatgpt.com/c/6b35f3f0-3384-83e8-8629-7d63c964e701), reaffirmed in the documentation-update instructions. The one-year capability objective is an aspiration recorded in [vision](VISION.md#rapid-bootstrapping-and-continuous-development), not a delivery commitment.

## D-004 — Objective Reality and Truth Seeking

**Accepted by the owner.** Adopt [A-000](AXIOMS.md#a-000--objective-reality-and-truth-seeking) as a foundational architectural commitment. A coherent model can still be empirically wrong. Learning under D-003 must actively expose and correct errors even when agreement would please a user. This adds one foundation after D-003. A-001 through A-005 and all operational policies remain drafts.

**Provenance.** In [Kernel Design and Cognitive Models](https://chatgpt.com/c/6b35f3f0-3384-83e8-8629-7d63c964e701), following “Stage 3: Minimal Cognitive Kernel Specification”, the owner explicitly required truth seeking while leaving accuracy mechanisms open. The current documentation request confirms adoption and specifies the title.

## D-005 — Foundational World Model research

**Accepted direction.** Maintain the tested kernel and take up the Foundational World Model next. Investigate existing scientific ontologies and the acquisition and compilation stages needed to transform large collections into reusable knowledge. The immediate milestone is a small [ontology ingestion experiment](E-007.md#e-007-initial-ingestion-and-evaluation). This updates research priority while retaining the earlier E-006 candidate and unfinished kernel questions.

**Rationale and scope.** The owner agreed to move to model design and requested deep research on Bronze acquisition, a possible Silver builder and optimized storage. The owner also asked how to avoid unsupported inference and research unfamiliar tasks selectively. The current handoff specifies the [development direction](ARCHITECTURE.md#development-sequence). Gold contracts, particular ontologies, implementations, retention thresholds and planning mechanisms remain proposals. D-003 and D-004 continue to govern revision and truth seeking.

**Basis.** [Kernel Design and Cognitive Models](https://chatgpt.com/c/6b35f3f0-3384-83e8-8629-7d63c964e701), owner’s “Agreed” message immediately before “1. Proposed Foundational World Model architecture”, subsequent questions and explicit current milestone instruction.

## D-006 — Knowledge pipeline lifecycle

**Authorized scope.** The owner authorized implementation of the [knowledge lifecycle](KNOWLEDGE-OPERATIONS.md) alongside D-005 research. Preserve immutable source artifacts and baseline manifests. Evaluate upstream changes separately from publication so corrections can be tested and prior reasoning replayed. D-003 and D-004 govern admission and revision. Technology, scientific mappings and detailed policies remain open.

**Basis.** The owner requested lifecycle design and subsequent implementation in [Knowledge Pipeline Review](https://chatgpt.com/c/6b3725f5-031c-83e8-84ba-253b528c673d), December 31, 2026. The subsequent owner instruction expressly authorizes implementation and limits this phase to documentation.

## D-007 — E-010 contract and review authority

**Superseded in part by [D-008](#d-008--automated-e-010-review).** The original trial design remains in force with the following change in authority.

**Accepted.** The owner approved the [E-010 pre-run contract](EXPERIMENTS.md#e-010-quantities-and-exact-conversions) as drafted at `f32bb9d` and reserved approval of each E-010 mapping revision. Each grant applies only to the exact evidence and scope under review. The owner expressly withheld implementation and execution authorization.

**Scope and rationale.** This bounded trial tests whether revised dependencies prevent stale conversions. Owner approval permits use within the trial only when evidence checks pass. [D-003](#d-003--automated-learning-with-evidence-based-revision-protection) continues to govern automated learning across domains. The owner raised the scaling cost of manual review. Delegation remains an [open governance question](OPEN-QUESTIONS.md#q-016--knowledge-operations).

**Basis.** Direct owner instruction following the E-010 contract review, “Approve the E-010 contract as drafted. I’ll approve each mapping revision.”

## D-008 — Automated E-010 review

**Accepted.** The owner explicitly replaced D-007’s individual signoff with automated evidence-based review and authorized implementation and execution of [E-010](EXPERIMENTS.md#e-010-quantities-and-exact-conversions). This supersedes the prior hold. [D-003](#d-003--automated-learning-with-evidence-based-revision-protection) applies to each revision. The policy evaluates evidence, records its reasons and withholds affected answers on gaps or disagreement. Routine changes proceed without an owner queue.

**Basis and limits.** The owner identified manual review of every unit as a barrier to learning. The current instruction delegates this bounded length trial. [D-006](#d-006--knowledge-pipeline-lifecycle) still governs publication. Changes to scientific scope or authority remain separate decisions.

## D-009 — Accumulate verified scientific Silver

**Accepted direction.** The owner instructed M-03 to integrate reusable, versioned scientific knowledge into the Foundational World Model and authorized automated evaluation, local implementation and execution. Keep prior experiments as controls and use [D-003](#d-003--automated-learning-with-evidence-based-revision-protection), D-005, D-006 and D-008 for revision, scope and publication. Extend automated review to supported SI base kinds in [E-011](EXPERIMENTS.md#e-011-reusable-scientific-silver). Scientific eligibility requires evidence for the specific operation.

**Basis.** Owner agreement in [Knowledge Pipeline Review](https://chatgpt.com/c/6b3725f5-031c-83e8-84ba-253b528c673d) after E-010 and the current explicit implementation instruction. Per-experiment compilation had left prior numerical evidence unavailable to fresh readers.

## D-010 — Measurement priority

**Accepted direction.** The owner moved M-03 to measurements, precision and uncertainty. [E-012](EXPERIMENTS.md#e-012-measurements-precision-and-uncertainty) builds on the [E-011 research release](EXPERIMENTS.md#e-011-binding-and-final-registry) under D-003, D-006 and D-009. The [minute and hour extension](STATUS.md#blockers-and-deferred-work) is deferred with its earlier resume step. Measurement evaluation can proceed independently.

**Basis.** [Knowledge Pipeline Review](https://chatgpt.com/c/6b3725f5-031c-83e8-84ba-253b528c673d) and the current owner instruction authorize bounded implementation and automated evaluation. Specific metrology interpretations remain subject to evidence.

## D-011 — Scientific computational relationships

**Accepted by owner in the post-workbench M-03 instruction.** M-03 should establish reusable, evidence-supported scientific computational relationships. M-05 should evaluate dynamic discovery and composition of computational paths. M-06 should evaluate autonomous investigation of missing computational prerequisites. This extends D-009 and D-010 without changing milestone order. The [future acceptance case](ARCHITECTURE.md#computational-paths) tests transfer beyond direct lookup.
