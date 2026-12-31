# Experiments

Experiment register for [Cognitive Constructs](../README.md). All experiments below are proposals; E-006 is a provisional candidate domain added to the original five. None has a documented execution, result, or conclusion. Read prior run records before planning work and preserve negative findings. See [architecture](ARCHITECTURE.md) and [open questions](OPEN-QUESTIONS.md).

## Register

| ID | Experiment | Status | Results and conclusions |
| --- | --- | --- | --- |
| E-001 | Minimal cognitive kernel | Proposed | Not run; none recorded. |
| E-002 | Discover an ordered dimension | Proposed | Not run; none recorded. |
| E-003 | Contradictory testimony | Proposed | Not run; none recorded. |
| E-004 | Concept composition and causal learning | Proposed | Not run; none recorded. |
| E-005 | LLM-assisted acquisition | Proposed | Not run; none recorded. |
| E-006 | Software engineering as a learning domain | Provisional proposal | Not run; none recorded. |

## Initial proof-of-concept experiments

The first prototype should focus on one cognitive capability at a time rather than building a large knowledge base or a general-purpose chatbot.

### Experiment 1: Minimal cognitive kernel

Implement a small candidate set of operations and specify their input/output semantics, preconditions, postconditions, and invariants. Test composition, reproducibility, and explanation traces. Investigate formal verification of a limited subset.

#### E-001 temporal reasoning scenarios

**Status: Proposed tests within E-001; none has been run.** Use the [kernel time distinctions](COGNITIVE-KERNEL.md#time-in-knowledge-representation) to specify fixture inputs, query target and evaluation times, known validity bounds, and expected judgments before execution. These scenarios do not add an experiment or an axiom.

A fictional football fixture can specify a score of 1–0 at match minute 10, 1–1 at minute 20, and 2–1 at minute 30. Keep the evaluator's complete event history separate from the reports supplied to the learner. Point observations do not by themselves disclose intervening transitions or current validity. Declare any complete transition history, interval evidence, persistence rule, or trusted correction separately; do not embed those answers in the observation interface.

| Proposed test | Expected behavior to specify and check |
| --- | --- |
| Historical query | After learning later scores, answer a query for minute 10 from the applicable evidence for minute 10; distinguish the best current reconstruction from what was believed at an earlier evaluation time. |
| Changing world states | Represent 1–0 at minute 10 and 1–1 at minute 20 as potentially compatible states at different times, not a contradiction or automatic retraction of the earlier score. |
| Stale observation | A report newly recorded at minute 35 that describes minute 20 must retain that observation scope; do not present 1–1 as the current score solely because the report is recent. |
| Unknown current state | Given only earlier point observations and no justified persistence, return unknown for the score at minute 35, while optionally reporting the last observed score and its time. Missing evidence does not establish that the score changed or stayed the same. |
| Matching-context contradiction | Supply incompatible scores for the same match, time, and score definition, or demonstrably overlapping asserted intervals. Retain and evaluate the conflict; distinct times or uncertain overlap do not automatically establish a contradiction. |
| Historical correction | In a separate error-injection variant, establish that a previously accepted report for minute 10 was mistaken. Correct that historical belief and dependent conclusions, retaining the original report and the reason for revision. This is different from a goal scored later. |
| Preserve valid history | Supply later legitimate state transitions without counterevidence about minute 10. Retain the supported earlier score and its historical conclusions; end or qualify current applicability rather than erasing valid history. |
| Derived temporal validity | Infer “home team leading” from 1–0 only for the supported time or interval. Do not carry it into the later draw; withdraw conclusions dependent on an invalidated persistence assumption while retaining independent support. Include a rule explicitly relating different times to check that temporal relations are preserved. |
| Delayed and out-of-order observations | Deliver older and newer observations in differing arrival orders with distinct observation, reporting, and recording times. Reconstruct supported chronology without overwriting it with arrival order, recompute affected conclusions, and reproduce results for an identical ordered history. Do not assume order-independent convergence without an explicit policy. |

Across these cases, vary known, unknown, and partially established validity intervals, uncertain boundaries, and a declared persistence rule that is later withdrawn. Assess unresolved answers and preserved justifications as well as answers returned. No passing outcome is claimed; these tests must expose unsupported temporal extrapolation and accidental loss of historical knowledge.

### Experiment 2: Discover an ordered dimension

Provide an initially unlabeled stream of scalar observations and opportunities to compare or change the observed state. Test whether the learner discovers ordering, changes, and meaningful groupings. Introduce human labels separately and evaluate whether they map to the discovered representations. Document what the interface already reveals about the underlying dimension.

### Experiment 3: Contradictory testimony

Establish a small set of experimentally supported beliefs. Introduce false claims, ambiguous claims, and legitimate counterexamples. Verify that the system does not silently overwrite established beliefs and that it can revise them when sufficiently strong evidence warrants it.

### Experiment 4: Concept composition and causal learning

In a simple simulated environment, expose the system to movement, contact, containment, and changes of state without explicitly providing the target rules. Evaluate whether the system can form reusable abstractions, predict novel situations, and distinguish correlation from causal effects using interventions. Avoid embedding the expected answers in the observation API.

### Experiment 5: LLM-assisted acquisition

Compare a learner receiving candidate assertions from an LLM with a learner receiving the same underlying evidence without that assistance. Measure whether the teacher speeds learning, whether erroneous assertions are caught, and whether the resulting reasoning system still operates after removing the LLM.

## Trust and continuous-learning test coverage

**Status: Unexecuted proposed extensions to E-001, E-003, and E-005; no new experiment ID or passing result.** Use explicit fixtures for eligibility policies, source/domain scope, category assignments, protection levels, and expected outcomes. Do not assume that the draft mechanisms already work. Preserve the existing E-001 temporal scenarios and test validity and personal scope alongside acceptance.

| Experiment | Proposed coverage and expected behavior to specify |
| --- | --- |
| E-001 — Automated acceptance and classification | Supply eligible inherited reference material alongside unverified or erroneous instruction. Check provisional acceptance with a traceable policy justification, deferred deeper checks, and unknown or suspended outcomes where support is insufficient. Category labels alone must not grant acceptance. |
| E-001 — Protection and authorization | Exercise the proposed L0–L3 assignments and authorized/unauthorized edits. Reject unauthorized foundational changes, require the relevant evidence for empirical revisions even from an authorized operator, and verify that personal beliefs and preferences do not silently enter shared knowledge. |
| E-001 — Auditable correction | Change a support or reliability assumption; inspect the affected dependency revisions and a recorded reversal. Preserve independent support, personal scope, historical validity, and the distinction between restoring a state and establishing truth. |
| E-003 — Correlated and coordinated poisoning | Repeat false claims, deliver apparently independent reports with one upstream source, and coordinate multiple sources. Check that repetition, popularity, and authority do not manufacture independent support or bypass conflict handling. |
| E-003 — Terminology and legitimate discovery | Attempt to change established empirical content through a definition edit; preserve the observations and explicit interpretation history. Separately provide strong applicable counterevidence against an L1 belief: protection must not make it immutable or prevent justified suspension and eventual revision. |
| E-005 — Fallible LLM instruction | Mix correct and incorrect teacher assertions and erroneous instructional references. Apply an explicit teaching policy, retain provenance, expose errors through independent checks, and verify reasoning after removing the optional LLM. |
| E-005 — Human feedback and transfer | Supply both mistaken and justified corrections during continuing tasks. Evaluate each correction, diagnose the underlying knowledge/rule error, and test whether retained corrections improve previously unseen tasks compared with a learner that only stores patched answers. |

Measure acceptance errors, detected and missed conflicts, explanation completeness, inappropriate cross-scope changes, retained learning, and verification cost under bounded fixtures; no numerical confidence scheme is implied. Specify what counts as adequate corroboration, a rigorous challenge, and a reversible correction before execution. The [continuous-learning cycle](ARCHITECTURE.md#automated-acquisition-and-continuous-learning) is the proposal under test, not an established outcome.

## Evaluation criteria

- Repeatability: identical inputs, knowledge state, and deterministic configuration produce the same result.
- Traceability: derived conclusions include premises, rules, and evidence references.
- Soundness: tested deductions conform to the selected formal semantics.
- Grounding: learned concepts can be tied to observations, actions, or grounded compositions.
- Generalization: learned concepts and rules work on previously unseen situations.
- Resilience: unsupported or adversarial testimony does not automatically become accepted knowledge.
- Adaptability: valid counterevidence leads to justified belief revision.
- Independence: core reasoning continues without an LLM or network service.
- Learning efficiency: measure observations and interventions required to acquire a concept.

## Execution records

Before running an experiment, add a dated record under its stable ID covering:

- The hypothesis and a measurable success or failure criterion.
- Initial knowledge, built-in assumptions, environment, inputs, and configuration.
- Method, controls, held-out cases, and reproducibility information.
- Observations and results, kept separate from interpretations.
- Conclusions, limitations, negative findings, and follow-up questions.
- Links to resulting decisions and the evidence or local artifacts supporting the result.

Preserve each run and its conclusions when later runs change the interpretation. No implementation or run artifacts are currently documented.

## Candidate extension to E-003 — Disagreeing probes

The truth-axioms discussion suggested two probes reporting different temperatures for the same ice sample. This is an unrun candidate scenario within E-003, not a completed experiment or a separate experiment.

Investigate whether the system can retain both reports, track their contexts, propose checks distinguishing a faulty probe from a real temperature difference, and revise only the beliefs affected by new evidence. Specify the available checks and the expected outcomes before running it. Use the result to evaluate the candidate principles in [Architecture#Foundational axioms — unresolved](AXIOMS.md#foundational-axioms--unresolved).

## E-006 — Software engineering as a learning domain

**Status:** Provisional proposal; no implementation or technology choice approved. **Hypothesis:** A domain-independent kernel can acquire programming knowledge, construct a semantic solution, use execution feedback to revise it, and retain justified discoveries that improve later work.

Software engineering is a candidate early domain because it offers formal constructs, explicit constraints, observable execution, automated testing, and opportunities for verification. Passing tests is evidence within their coverage, not proof that arbitrary requirements are satisfied. This is a proposed application of the general kernel, not a coding-assistant product definition.

**Proposed method:** Begin with bounded, explicit requirements. Supply documented instruction separately from task-specific answers. Have the learner represent requirements and relevant concepts, construct a semantic solution, compose and generate code, execute checks, analyze failures, revise the solution, and retain validated knowledge with provenance. Start with a restricted requirement interface rather than presuming general-purpose natural language.

**Controls and evaluation:** Compare performance before and after retained learning and against a no-retained-learning baseline. Use held-out tasks and counterexamples to test whether abstractions transfer beyond memorized solutions. Track requirement satisfaction, test coverage and failures, explanation quality, observations and search cost, and whether learned rules survive contradictory feedback. Identify all supplied language semantics, tests, tool capabilities, and teacher contributions. Confirm that solution construction and revision can proceed without an LLM at runtime. Fix success criteria, resource limits, and independent checks before running; no scores or results are reported here.

## Creativity and transfer evaluation

**Status:** Candidate extensions to E-004 and E-006, not completed experiments. Test composition, analogy, abstraction, and hypothetical alternatives on tasks whose exact solutions were not supplied. Evaluate usefulness and novelty against an explicit prior-knowledge baseline and check the result independently. Measure search cost and failed alternatives as well as successful output. Transfer learned constructs to another bounded domain before claiming a domain-independent capability. See the [kernel creativity hypothesis](COGNITIVE-KERNEL.md#creativity-as-a-capability-to-investigate) and [open evaluation questions](OPEN-QUESTIONS.md#q-010--creativity-and-long-term-capability).
