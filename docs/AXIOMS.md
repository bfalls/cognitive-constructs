# Foundational axioms

## A-000 — Objective Reality and Truth Seeking

**Consensus is neither a necessary nor a sufficient condition for objective truth.** A lone observation can expose an error shared by everyone else. Agreement can reflect a shared mistake. Assess how each observation was acquired and what it actually establishes.

**Accepted foundation under [D-004](DECISIONS.md#d-004--objective-reality-and-truth-seeking).** Objective reality exists independently of individual, collective and system beliefs. The cognitive model aims to represent it as accurately as possible. Acceptance cannot establish truth. Humans, sources and the system itself can all be wrong.

Evidence and valid reasoning take precedence over persuasion, popularity, authority and desired conclusions. Never distort factual judgments to appease users. Distinguish subjective experience from claims about external causes. Communicate uncertainty and limitations honestly.

Actively seek discrepancies by testing predictions and investigating failures. Correct errors, including the system’s own, and keep established knowledge responsive to legitimate counterevidence. Convergence toward objective truth is not guaranteed.

Operational mechanisms remain provisional. [Open questions](OPEN-QUESTIONS.md) retain unresolved choices; [decisions](DECISIONS.md) record adoption only when explicit.

Two proposed applications of this commitment are [rechecking compiled judgments](FOUNDATIONAL-WORLD-MODEL.md#gold-evaluation-and-reuse) and [challenging proposed prerequisites](ACTIVE-KNOWLEDGE-ACQUISITION.md#vehicle-battery-evaluation). These operational proposals carry no additional axiom adoption.

## Foundational axioms — unresolved

The additional axiom set A-001 through A-005 remains unadopted. The remaining question is how the system should evaluate truth claims, evidence, conflicting reports, and belief revision before finalizing the kernel.

### Initial discussion — retained for history

The truth discussion proposed four starting points for evaluation:

1. Claims need explicit conditions under which they can be evaluated as true or false.
2. Accepted beliefs need traceable justifications; testimony records a reported claim and does not establish its truth automatically.
3. Deductive conclusions depend on their premises; loss of support requires reevaluating dependent conclusions.
4. The system may suspend judgment, retain competing hypotheses, and seek discriminating evidence.

These are candidate principles from the discussion, not adopted axioms. See [Open Questions#Q-001 — Truth and foundational axioms](OPEN-QUESTIONS.md#q-001--truth-and-foundational-axioms). Formal correctness of inference and factual reliability of premises remain distinct.


### Draft v0.1 — Five candidate axioms

**Status:** Draft for review; unadopted. [Bounded tests](EXPERIMENTS.md#execution-records) exercise selected consequences. The set remains unvalidated. This expands the four starting points above into five candidate commitments. Minimality and sufficiency have not been demonstrated.

Here, an axiom is a proposed constraint on how the engine represents and evaluates claims. These commitments do not establish an infallible method for discovering truth. A claim's truth concerns whether what it asserts holds under its interpretation and conditions; acceptance is the engine's revisable judgment given available evidence. Acceptance does not make a claim true, and withholding acceptance does not make it false.

#### A-001 — Evaluate interpreted claims under explicit conditions

A truth judgment applies to an interpreted proposition with a specified scope. Entity identity, time, place, units, and other relevant conditions must be represented when they affect meaning or applicability. Unresolved meaning or scope must remain explicit rather than being silently supplied.

**Consequence:** “The sample is cold” cannot be compared with “the sample is hot” until the sample, relevant time, and category meanings are aligned. Different times or meanings may explain an apparent contradiction. Missing context does not prove either statement false. Interpretation itself is revisable and must retain its provenance.

#### A-002 — Acceptance requires traceable, noncircular justification

Every accepted empirical belief must have a recorded justification linking it to evidence and the assumptions used to interpret that evidence. Every accepted deduction must identify its premises and rule. Built-in definitions and axioms must be explicitly identified as commitments. A claim cannot supply its own justification through repetition or a cycle of dependent claims with no independent support.

**Consequence:** A probe output supports “probe P reported value V” directly within the interface model. Inferring the sample's temperature also depends on calibration, placement, timing, and other measurement assumptions. A teacher's assertion establishes a report; acceptance of its content needs an explicit source-reliability or other justification. Evidence records may be challenged or invalidated without erasing their history. Copying one report does not create independent corroboration.

#### A-003 — Inference preserves its conditions and dependencies

A derived conclusion is warranted only to the extent licensed by its premises, applicable rule, and scope. Deductive validity must be distinguished from empirical support. Induction and abduction produce defeasible hypotheses or judgments, not deductive guarantees. Conclusions retain the dependencies needed to reevaluate them when premises, interpretations, or rules change.

**Consequence:** A valid proof from an unsupported premise remains conditional. A conclusion with two independently sufficient justifications need not lose acceptance when only one is withdrawn. Self-supporting dependency cycles cannot keep a conclusion accepted after its external support is removed.

#### A-004 — Missing or conflicting support permits suspended judgment

Absence of support for a claim is not support for its negation unless an explicit, scoped completeness assumption licenses that inference. Evidence for and evidence against a claim must remain distinguishable. When both are present, retain the conflict and prevent it from licensing unrelated conclusions. A conflict must not be resolved merely by arrival order, repetition, or an arbitrary preference for an existing belief.

**Consequence:** For a proposition P, track whether there is currently qualifying support for P and for its explicit negation under the same conditions: neither, positive only, negative only, or both. These are evidence configurations, not four declarations of objective truth, confidence levels, or an adopted logic. Positive-only support does not automatically establish acceptance. “False” must not be used as a synonym for “not accepted.” Ambiguity about meaning is recorded separately from an evidence conflict.

#### A-005 — Revision follows changed justification and preserves history

When relevant evidence, assumptions, interpretations, or rules change, reevaluate affected claims and their transitive dependents against their remaining justifications. Preserve prior states and the reason for each change. Unsupported claims may lose acceptance; newly supported claims may gain it. Independent support and unaffected beliefs must be retained unless their own justification changes.

**Consequence:** Invalidate a faulty probe's evidential use rather than deleting its recorded output. Reevaluate every conclusion relying on that probe, including assumptions about its reliability. Keep a conclusion if another sufficient justification survives. A change of the world at a later time adds a new contextual claim; it does not by itself retract a valid earlier observation.

### Temporal implications of A-001 through A-005

**Status: Provisional clarification of the existing five axioms, not a sixth axiom.** The [kernel temporal proposal](COGNITIVE-KERNEL.md#time-in-knowledge-representation) defines the time distinctions; these are their epistemic implications.

| Existing axiom | Temporal implication |
| --- | --- |
| A-001 | Evaluate a proposition at its stated time or interval and relevant temporal precision. The time of learning a claim is not automatically the time it describes. Unresolved temporal scope remains explicit. |
| A-002 | Preserve when evidence was observed, reported, and recorded, together with the basis for its claimed validity. A recent report can describe an old event; timestamp recency alone does not justify a current-state belief. |
| A-003 | Preserve temporal premises, rule applicability, and any persistence assumptions in a conclusion's justification. A rule may relate different times explicitly; inference must not silently extend a conclusion beyond the times warranted by that rule and its premises. |
| A-004 | Different values at different times can represent change rather than contradiction. Check incompatibility only within matching or demonstrably overlapping temporal scopes and other matching conditions. Unknown overlap calls for clarification; missing current evidence permits an unknown current state. |
| A-005 | Distinguish a world-state transition from correction of a belief about that state. A transition can end a state's applicability without making it false at an earlier time. A correction revises the affected historical claim and dependent conclusions while retaining the original report and judgment history. |

A historical proposition may remain currently accepted as a statement about the past while its content no longer describes the present. Conversely, preserving a previously accepted judgment for audit does not preserve its factual acceptance after a justified correction. Do not erase valid historical knowledge merely because the world changed, or retain an erroneous historical belief merely because it was once accepted. Proposed cases are part of [E-001](EXPERIMENTS.md#e-001-temporal-reasoning-scenarios).

### Knowledge origin and justification

**Provisional application of A-001 through A-005; no new axiom is adopted.** Keep the origin of knowledge distinct from whether its content is accepted:

| Origin | Evidence interpretation to retain |
| --- | --- |
| Firsthand observation | What an instrument or interface recorded, plus the assumptions connecting the record to a world claim. |
| Inherited knowledge or testimony | Who asserted what, the cited basis, context, reliability assumptions, and any dependence on other reports. Established human knowledge can be acquired without independently repeating every discovery, while retaining a revisable justification. |
| Simulation or external perception output | What a model produced, its interpretation and limitations, and the separate justification for applying it to the target environment. |
| Inferred or independently discovered knowledge | Premises, rule or search procedure, built-in assumptions, and the evidence used to evaluate the conclusion. Novelty is not evidence of truth. |

No source category is automatically infallible, and firsthand sensing is not automatically superior to well-supported inherited knowledge. The acquisition routes are defined in [architecture](ARCHITECTURE.md#cognitive-development-and-knowledge-acquisition). Acceptance criteria and source-reliability updates remain [open](OPEN-QUESTIONS.md#q-002--evidence-eligibility-and-acceptance). Foundational commitments are explicit starting assumptions under review, not empirical truths established by the mere existence of a sensor or teacher.

### Provisional evidence acceptance policies

**Status: Draft operational policies supporting [D-003](DECISIONS.md#d-003--automated-learning-with-evidence-based-revision-protection), not additional axioms or validated algorithms.** A-001 constrains interpretation, domain, personal scope, and temporal applicability across every policy. Evidence eligibility is distinct from unconditional acceptance of its content; a policy may license provisional acceptance of a claim with a recorded justification.

| Policy | Proposed behavior | Related existing axioms |
| --- | --- | --- |
| EP-001 | Automatically accept eligible evidence under explicitly configured source and domain policies, permitting justified provisional claim acceptance without per-fact human approval. | A-001, A-002, A-003 |
| EP-002 | Preserve provenance, assumptions, and justification for every accepted claim. | A-001, A-002, A-003 |
| EP-003 | Suspend unqualified judgment when eligible evidence materially conflicts and no justified resolution is available. | A-001, A-004 |
| EP-004 | Reevaluate accepted beliefs when their justification changes or is invalidated, preserving independent support and affected dependencies. | A-003, A-005 |
| EP-005 | Return unknown when sufficient applicable justification is unavailable. | A-001, A-002, A-004 |

Initial source eligibility may be manually configured. Reliability assessment must consider the source, domain, evidence type, applicability, demonstrated reliability, and upstream dependencies rather than a universal trustworthy/untrustworthy label. No empirical source is automatically infallible. Do not invent numerical confidence scores. Autonomous assessment and revision of source reliability, conflict thresholds, and sufficiency criteria remain [research questions](OPEN-QUESTIONS.md#q-002--evidence-eligibility-and-acceptance).

| Evidence type | Proposed handling |
| --- | --- |
| Formal proof | Accept a checked conclusion only within its stated premises, definitions, and rule semantics. A proof does not establish unsupported empirical premises. |
| Executable verification | Accept only what the execution, tests, or verification actually cover, with environment and specification assumptions retained. |
| Direct observation | Permit provisional acceptance subject to measurement reliability, interpretation, and temporal scope. |
| Established reference materials | Permit automated provisional acceptance under an explicit domain/source eligibility policy, preserving the reference and assumptions. |
| Independent corroboration | Strengthen a justification only insofar as independence and applicability are supported; duplicated upstream testimony is not independent evidence. |
| Unverified testimony | Retain as a reported claim pending sufficient justification. |
| LLM-generated instructional knowledge | Permit provisional acceptance only under an explicit teaching policy; retain teacher and evidence provenance. The LLM remains an optional teacher, not the runtime reasoning engine. |
| Opinion and speculation | Retain attributed or hypothetical content separately from established shared factual knowledge. |

The [proposed categories and protection levels](ARCHITECTURE.md#knowledge-categories) affect the required checks, not the truth of a claim by themselves. Authorization never substitutes for evidence. These policies must preserve the [temporal implications](#temporal-implications-of-a-001-through-a-005): old reports cannot establish a current fact by recency of ingestion, and historical corrections must not erase valid earlier states or their audit history.

### Draft operational consequences

These are a proposed way to make the axioms testable, not a selected schema or implementation:

- Give claims stable identifiers, interpretations, contexts, and explicit negations where defined.
- Give evidence records identifiers, origins, observation and recording times when relevant, applicability conditions, and any shared upstream source.
- Give justifications references to evidence, premises, rules, and assumptions; distinguish alternative sufficient justifications from premises jointly required by one justification.
- Keep evidence configuration separate from acceptance status and from source or measurement uncertainty. No numerical confidence model or acceptance threshold is selected.
- Record revision events with the triggering change, affected justifications, and before/after judgments. Recompute support so cycles cannot manufacture or preserve support without a valid basis.
- Make any tie-breaking, iteration order, stopping rule, and configuration explicit so the same initial state and ordered event history produce the same result. Identical final evidence sets need not produce identical states unless order independence is separately established.

The draft requires conflict containment but does not choose a paraconsistent logic, a classical-consistent working subset, or another formalism. Selecting rules that actually enforce these constraints remains open in [Open Questions](OPEN-QUESTIONS.md).

### Worked thought experiment — Disagreeing probes

This is an illustrative walkthrough, not an experiment result. Let P mean “sample S has a temperature below 0 °C at time t and location L.” Probe A reports −2 °C and probe B reports +3 °C. Assume, provisionally, that their measurement intervals do not cross 0 °C and that each probe measures the same location and time. Their reports are compatible as records of what each probe reported; the temperature conclusions inferred from them conflict if both measurement justifications are provisionally eligible.

| Event | Required handling under the draft |
| --- | --- |
| Both reports arrive | Preserve both reports and their measurement assumptions. Record support for P and its negation; flag the empirical conflict. Suspend an unqualified temperature judgment pending a justified resolution. |
| Timing or placement turns out to differ | Revise the interpretation or context. Recheck whether there is still a conflict about one proposition. Preserve the initial interpretation and reason for correcting it. |
| A reference check supplies evidence that probe B is miscalibrated | Record the check and its assumptions. If the evaluation policy warrants invalidating B's measurement justification, remove that justification from current support and reevaluate dependents. The reference is also fallible. |
| A separate justification for a dependent conclusion survives | Retain the conclusion if that justification still meets the acceptance policy. Do not withdraw it merely because one supporting path failed. |
| No check discriminates between explanations | Keep the conflict unresolved and retain the competing explanations. Determinism permits a reproducible “unresolved” result. |
| The sample later warms | Add a claim for the later time. Do not treat a later temperature as proof that the earlier claim was mistaken. |

The checks, evidence policy, and expected outcomes must be specified before running the scenario in [Experiments](EXPERIMENTS.md). No scenario outcome is reported here.

### Why these five are the proposed minimum

Each commitment addresses a different failure mode: comparing different meanings or contexts (A-001), accepting unsupported or circular claims (A-002), overstating what an inference establishes (A-003), confusing ignorance with falsity or letting conflict justify anything (A-004), and retaining stale conclusions or deleting valid alternatives during revision (A-005). This is an engineering rationale for a small starting set, not a proof that no smaller or different set would suffice.

Acceptance policies, source reliability, formal logic, representation, and revision algorithms remain unresolved in [Open Questions#Q-002 — Evidence eligibility and acceptance](OPEN-QUESTIONS.md#q-002--evidence-eligibility-and-acceptance) through [Open Questions#Q-006 — Testing sufficiency and minimality](OPEN-QUESTIONS.md#q-006--testing-sufficiency-and-minimality).
