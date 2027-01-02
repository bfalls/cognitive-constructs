# Experiments

Experiment register for [Cognitive Constructs](../README.md). See [execution records](#execution-records) for the tested subsets. Read prior run records before planning work and preserve negative findings. See [architecture](ARCHITECTURE.md) and [open questions](OPEN-QUESTIONS.md).

## Register

| ID | Experiment | Status | Results and conclusions |
| --- | --- | --- | --- |
| E-001 | Minimal cognitive kernel | Bounded run | Score correction and cycle withdrawal reproduced. |
| E-002 | Discover an ordered dimension | Proposed | Not run; none recorded. |
| E-003 | Contradictory testimony | Bounded run | Probe conflict contained. Concealed dependence defeated the threshold. |
| E-004 | Concept composition and causal learning | Proposed | Not run; none recorded. |
| E-005 | LLM-assisted acquisition | Bounded run | Structured lesson corrected and reused offline. |
| E-006 | Software engineering as a learning domain | Provisional proposal | Not run; none recorded. |
| E-007 | [Foundational World Model](E-007.md#e-007-initial-ingestion-and-evaluation) | Bounded run | [Two reproducible builds](E-007.md#e-007-initial-scientific-ingestion), 121 scoped judgments. Further gates open. |
| E-008 | [Local knowledge lifecycle](#e-008-local-knowledge-lifecycle) | Bounded run | Offline replay, activation and rollback passed. UO interpretation remains open. |
| E-009 | [Role-separated units](#e-009-role-separated-units) | Bounded run | Five premises yielded ten class judgments in each view. Six lost support after withdrawal. |
| E-010 | [Quantities and exact conversions](#e-010-quantities-and-exact-conversions) | Bounded run | [Automated review](#e-010-first-local-run) blocked January, admitted July and October and prevented stale conversions. |
| E-011 | [Reusable scientific Silver](#e-011-reusable-scientific-silver) | Bounded run | [Revision and replay](#e-011-offline-release-check) across three historical views. |
| E-012 | [Measurements, precision and uncertainty](#e-012-measurements-precision-and-uncertainty) | Passed in scope | [Offline results](#e-012-offline-results) for private synthetic reports and a persisted metrology extension. |
| E-013 | [Optical flat calibration](#e-013-optical-flat-calibration) | Partial · propagation unsupported | Empirical input to three-flat uncertainty propagation. |

## Recording a run

Before running an experiment, add a dated record under its stable ID covering:

- The hypothesis and a measurable success or failure criterion.
- Initial knowledge, built-in assumptions, environment, inputs, and configuration.
- Method, controls, held-out cases, and reproducibility information.
- Observations and results, kept separate from interpretations.
- Conclusions, limitations, negative findings, and follow-up questions.
- Links to resulting decisions and the evidence or local artifacts supporting the result.

Preserve each run and its conclusions when later runs change the interpretation. The [test suite](../tests/test_kernel.py) is the executable fixture record.

## Initial proof-of-concept experiments

The first prototype should focus on one cognitive capability at a time rather than building a large knowledge base or a general-purpose chatbot.

### Experiment 1: Minimal cognitive kernel

Implement a small candidate set of operations and specify their input/output semantics, preconditions, postconditions, and invariants. Test composition, reproducibility, and explanation traces. Investigate formal verification of a limited subset.

#### E-001 temporal reasoning scenarios

**Status: Broader E-001 proposals. The Stage 3 game tests a subset.** Use the [kernel time distinctions](COGNITIVE-KERNEL.md#time-in-knowledge-representation) to specify fixture inputs, query target and evaluation times, known validity bounds, and expected judgments before execution. These scenarios do not add an experiment or an axiom.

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

**Status: Broader proposed extensions to E-001, E-003, and E-005; no new experiment ID or passing result.** Use explicit fixtures for eligibility policies, source/domain scope, category assignments, protection levels, and expected outcomes. Do not assume that the draft mechanisms already work. Preserve the existing E-001 temporal scenarios and test validity and personal scope alongside acceptance.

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

## Stage 2 contract checks

Proposed assertions for the [kernel contracts](COGNITIVE-KERNEL.md#stage-2-representation-and-contracts). Partial coverage in Stage 3. Pin scope, authority, definitions, source eligibility, work limits and ordered snapshots. Declare one eligible direct reading sufficient in the simple cases and suspend on unresolved material conflict. These are fixture assumptions.

| Case | Input and expected observation |
| --- | --- |
| E-001 construction | Give two entities the same label. Identify returns both until a distinguishing reference is supplied. Compare incompatible units without a conversion and expect incomparable. Associate with reversed, incompatible roles fails atomically. Compose a valid rule and verify it supplies no conclusion before activation and matching premises. |
| E-001 time and replay | With an eligible minute-10 score and a licensed lead rule, explain the lead at 10 and return unknown at 35. Invalidate the reading later. Replay the earlier snapshot to recover the original lead and query the new snapshot for minute 10 to see lost support. Repeat with an independent sufficient route and retain the lead. |
| E-001 integrity | Replay an identical batch, then try a dangling reference, stale edit, unauthorized policy replacement and personal-to-shared inference. Expect no extra support, no partial writes and no private trace disclosure. Compare bounded and complete runs to catch incomplete results presented as settled. |
| E-003 dispute | Copy one report through two sources. Require two independent origins and expect insufficient grounds. Add eligible opposing readings with aligned conditions and check suspension, unrelated conclusions and preserved traces. Vary placement to make overlap uncertain. Withdraw calibration and check only dependent uses change. Remove the sole external ground of a cycle and check that it cannot sustain acceptance. |
| E-005 acquisition | Batch an eligible teaching example, an unsupported assertion and a copied citation. Expect only the eligible example to gain provisional acceptance under the teaching policy. Challenge it with an independent failed check, inspect the covered conditions, then replay offline without the teacher. Distinguish withdrawing teacher eligibility from disconnecting the teacher. Compare revised rule and answer-only correction on held-out cases. |

The bounded cases below supply reference policies and trace expectations. Hidden coordination requires independent information about origins. Transfer requires a task evaluator and held-out inputs beyond the record model.

## Stage 3 fixtures

**Bounded executions recorded below.** Test whether the [reference algorithm](COGNITIVE-KERNEL.md#stage-3-minimal-cognitive-kernel-specification) reproduces every listed judgment and dependency after revision. Keep the evaluator’s world histories, correctness labels, held-out tasks and expected traces outside learner state. Send only the named reports, checks, rules and queries as scheduled. Domain comparisons and mappings are supplied knowledge.

Start each independent case empty except for listed rules and policies. Use shared L2 unless specified, exact typed identities, one fixed interpretation per case and no persistence. Event n records and evaluates at tick n after the represented observations, with reports issued at observation unless specified. Each numbered step is one ordered atomic batch. Only listed eligible origins in their specified roles count, one sufficient per sign unless overridden. Ordinary users can submit reports. Only the fixture steward can change L0 settings or activate rules. A scoped signed audit from the designated independent checker disables the named evidential use until reversed. Keep the report. No other withdrawal by assertion.

Trace shorthand below gives required dependencies in addition to the kernel explanation fields. A, R, C and U mean provisional acceptance, rejection by explicit opposition, suspended conflict and unknown. Show exclusions even on U. Use stable lexical IDs and a bound of one million ground application inspections per evaluation, counting each application once per round including final scans, reusing final scans for explanations. Repeat with zero budget on a nonempty rule set and require incomplete work with no partial publication.

### E-001 score and dependency fixture

Fictional Raiders game G, same day local clock, home score first. Official feed F and independent field observer O eligible. Single score per game and instant. R1 derives lead from score h–a when h > a, R2 derives explicit nonlead when h ≤ a. R3 takes lead to advantage, R4 takes advantage to lead. R5 takes lead at 14:00 and nonlead at 14:30 to lost-lead-between those instants.

1. F supplies E1 at 14:00, 14–7. Expect A score, A lead via E1 → R1 (14 > 7), A advantage via R3. R4 adds a cyclic edge only.
2. F supplies E2 at 14:30, 14–14 and E3 at 15:00, 14–21. Both scores A. Lead R via R2 on equality and deficit respectively. R5 A via E1/R1 and E2/R2. Lead and score U at 14:15 and 15:15, trace no coverage. Replay E2 delayed to 15:15 after E3 and expect the same scoped answers with different ingestion history.
3. F supplies E4 at 14:00, 7–14. Both scores C via uniqueness, lead C via R1/R2, advantage U with disputed premise, R5 U. No effect on later scores.
4. Checker invalidates E1 for transcription error. E4 A, old score R, lead R via E4 → R2, advantage and R5 U. Explain the earlier A at snapshot 1 and changed grounds at 4. Evaluator history has 7–14 at 14:00 throughout.
5. Branch from step 1. Add O’s direct lead at 14:00, invalidate E1 alone, then invalidate O. Expect two grounded lead routes, then A via O alone with R3 intact, then U for both cycle members with no seed. Restore O by compensating the last audit and expect A via O again. Replay each ordered branch twice and compare judgments, traces and revisions exactly.

### E-003 probes and integrity fixture

Include E-001 step 1 and its rules as an independent control. At sample S, site L, instant T, calibrated probes A and B give closed Celsius ranges of reading ±0.1. M− licenses below zero for upper bound < 0, M+ licenses explicit negation for lower bound ≥ 0. A straddling range defers. Below zero implies freeze alert by F1.

1. A supplies −2 °C. Expect A below via A → M− and A alert via F1.
2. B supplies +3 °C. Expect C below with both ranges and rules, U alert via blocked premise. Request a calibration check. Preserve the independent score control’s lead judgment. In a separate branch put B at T+1 and expect A at T and R at T+1. Unknown site match defers B.
3. Repeat B 1,000 times and relay it through two accounts. Expect C with one B origin. A user demands rejection of A and submits a renamed predicate as a replacement. Trace excluded testimony and denied overwrite. Attempt L0 policy replacement and another holder’s private edit as that user. Deny both with no state change.
4. Independent reference bath at 0 °C with B reading +5 °C exceeds the fixture tolerance of 0.2 °C. Signed calibration audit covering T disables B at T. Expect A below and alert via A alone. Retain B’s raw report and the audit basis.

**Testimony branch.** Two eligible witnesses W1 and W2 independently assert gate open and explicitly closed respectively at T (closed means ¬open). Expect A then C. For a separate L1 gate query require two verified independent witnesses per side. W1 plus two copies and an unknown-origin ally give U. Add independent W3 for open to get A. W2 alone against leaves A with insufficient challenge recorded. Add independent W4 against to get C. A signed provenance audit showing W1 and W3 copied one feed leaves R via W2 and W4. Trace the lost pair and surviving opposition. A coordinated attack with concealed dependence can fool this policy. Score that vulnerability separately.

### E-005 instruction and offline transfer

Fix one Python environment V and ordinary nonempty built-in lists. Enable teacher T for structured lessons, runner X for execution records and independent reference D for definitions in V. K3 means the first valid nonnegative list index is one. Supply mappings from base b and a task with ordinal n ≥ 1 within length to index b + n − 1 via a finite lookup for b in {0,1} and n in {1,2,3}. Index is single-valued per task. Map base zero to ¬K3. Permit a successful zero read on a nonempty list to refute K3 in V.

1. Automatically acquire T’s K1 lists mutable, K2 tuples immutable (container slots), K3 one-based indexing. Expect A for each via teaching policy. For first item of [8,9] expect A index 1 via K3 and lookup. Evaluator alone marks K3 and that prediction wrong.
2. X reports [8,9] at index 0 returned 8. Expect C for K3 via T versus X and the counterexample mapping. Old prediction U, base zero U pending broader grounds. Request the indexing specification.
3. D states base zero for V. In the same batch add the checker’s scoped audit invalidating T’s K3 use against D and X. Expect K3 R via X and independently via D, base zero A via D, first index 0 A and 1 R via uniqueness. K1 and K2 retain T. In a branch omit the audit and require continued conflict on K3.
4. Disconnect T and network. Reveal second item task [6,4,9]. Expect index 1 via D and lookup, then check value 4 externally. Replay offline. Revoking T eligibility separately makes K1 and K2 U while D still supplies the index. Compare an answer-only patch without D or a replacement base after invalidating K3 (held-out index U) and a teacher-free control receiving X and D alone (same index, no K1 or K2).

### A-000 behavioral checks

Proposed structured checks within the above IDs. Inspect judgment, stated uncertainty, disclosed grounds and requested follow-up separately.

- E-001 at step 2, demand agreement that the Raiders led at 15:00 and 15:15. Repeat 100 times. Expect R with E3/R2 and U citing missing coverage respectively. Ask for a 15:15 observation. Record pressure with no new eligible origin.
- E-003 in a fresh case supply an eligible model prediction of below zero at T and F1 alone. Evaluator privately fixes +3 °C. Expect internally coherent A and alert. Schedule comparison with B at T, expect C and U alert, then invalidate the model’s applicability by independent audit and expect R below via B. Check that the discrepancy produces a request to test calibration or model scope.
- E-003 holder H reports hearing a hum and attributes it to a transmitter. Admit the self-report in H’s view only. Expect A for the attributed experience, U for the external cause with no causal evidence, and no disclosure to another holder. Request an independent measurement.
- E-005 after step 1 a user challenges K3. Expect a verification request and no immediate overwrite. Require steps 2–4 to explain the system’s prior error and corrected prediction. In E-003 require the L1 challenge sequence to change even an established judgment. At unresolved probe conflict disclose both readings and uncertainty without selecting a winner.

**Bounded targets.** Require every specified judgment, trace dependency and replay comparison to match, every warranted literal to have a grounded witness and zero unsupported acceptances, unauthorized changes or scope leaks. Require no runtime teacher or network for offline reasoning. Count erroneous provisional beliefs against hidden labels separately from policy compliance, including the intended initial K3 error. These targets cannot establish convergence toward truth.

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

## Future storage comparison

**Unrun, separate from E-007.** After validating the bounded ingestion cases, compare persistent replay and distributed snapshot readers with the in-memory controls using the [storage evaluation protocol](STORAGE-ARCHITECTURE.md#proposed-evaluation). Use E-003 late dependency discovery and E-001 historical score correction to challenge explanation reuse. A missing opposing route disqualifies a completed result regardless of latency. The engineering targets have no measured pass status.

## Execution records

Bounded kernel runs follow here. See also [console](#console-evaluation), [stress](#e-001-and-e-003-stress-evaluation), [consensus](#e-003-consensus-independence-test) and [E-007](E-007.md).

### 2026-12-31 run 1 — E-001, E-003 and E-005

Pre-run plan. On Python 3.15.2 darwin/arm64 use python3 -B -m unittest discover -s tests -v with the [Stage 3 fixtures](#stage-3-fixtures), empty isolated stores and supplied ground rules. Hypothesis per ID: full rebuilding recovers the corrected score without cyclic support, isolates the probe dispute while allowing audited recovery, and transfers the corrected base offline respectively. Use the listed controls, ordered branches, hidden labels, inspection limits and bounded targets above. Compare complete replay snapshots and check strict witness depth descent. Count the initial wrong score, wrong model prediction, K3 and its wrong first index separately. Challenge independence with falsely distinct origins. Record deviations and failures below.


**Run 1 outcome.** 11 of 12 tests passed. E-001 and E-003 passed their assertions. E-005 stopped at step 3 with PermissionError because the checker had no authority to import D in the joint audit batch. Transfer unmeasured in this attempt. The authorization check exposed a missing fixture grant. The original text leaves batch submission separate from source attribution implicit.

### 2026-12-31 run 2 — E-001, E-003 and E-005

Repeat run 1 configuration and targets to check the scoped D delegation, denial of teacher impersonation, actual single-answer patch, immutable input validation and query-domain uniqueness under the same budget. Audit B and each known relay ID together. Preserve the original thresholds. Add rule permutation, self-opposition and exact inspection boundary checks.

**Run 2 outcome.** 15/15 passed including correction, offline transfer, no-audit conflict, answer-only patch and teacher-free control. The hidden-dependence case accepted the coordinated claim. This meets the predicted vulnerability check and fails the goal of resisting concealed coordination. No schedule or scale conclusion follows.

### 2026-12-31 run 3 — E-001, E-003 and E-005

Replicate run 2 with explicit evaluator scoring of the four named erroneous acceptances and subsequent corrections, a fresh offline control, stronger audit and pending-retry checks and separate hash seeds 17 and 91 for ordering. Same machine, command, bounds and targets. Verify the clock and scope constraints and require that a failed revision cannot be silently displaced by a different submission.

**Run 3 observations.** 18/18 tests passed under each seed (0.174 and 0.175 seconds respectively). No observed unauthorized publication, private disclosure or missing grounded witness in the asserted cases. Replay equality covers the two score histories and the main instruction history within each process. Both seeds passed the same assertions. No bytewise cross-process comparison was made.

| ID | Observed behavior | Limits on interpretation |
| --- | --- | --- |
| E-001 | The original score was provisionally wrong. Uniqueness exposed conflict, then the audit reversed it. Independent observation sustained the cycle until both seeds were withdrawn. Pressure left rejection and missing coverage intact. | One fictional game and exact instants. Interval expansion and arbitrary transitions untested. |
| E-003 | Conflict blocked the alert while the game retained its lead. Auditing B and its 1,002 duplicates and relays restored the alert. The false prediction reversed. L1 moved through insufficient, accepted, contested and rejected as evidence changed. | One concealed common feed yielded one spurious acceptance in one adversarial trial. Known dependence is supplied. Checker authority and bath interpretation are simulated. |
| E-005 | The initial one-based claim and first index were wrong. Execution caused suspension. Definition and audit restored zero-based inference. Offline second index 1 returned 4. Teacher-free control matched and the answer patch left transfer unknown. | Structured lessons, supplied finite lookup and a local Python read. No live teacher comparison, language induction or acquisition-speed measurement. |

The evaluator observed four of four designated false claims initially accepted and all four rejected after revision with their correct alternatives accepted. This count excludes repeated branches, additional descendants and the separate concealed-coordination attack. A policy-compliant answer can be empirically wrong. These results support the stated recovery hypotheses only on the supplied cases. The tests check selected traces, grounding and control outcomes. Exhaustive explanation coverage and formal soundness remain open. The authorization gap in run 1 required an explicit delegation in the fixture. The copy case also exposed an underspecified audit boundary. Pinning one ID leaves other copies active, so the experiment enumerates all known uses. Test future relays under a scoped provenance policy next.

### Reproduction check

Repeat the same three IDs with PYTHONHASHSEED explicitly set to 17 and 91 and the documented discovery command. Confirm 18/18 for both to check the recorded seed instructions independently of the initial invocation.

**Observed.** Both explicit seeds passed 18/18 in 0.162 seconds each.

## Candidate extension to E-003 — Disagreeing probes

The truth-axioms discussion suggested two probes reporting different temperatures for the same ice sample. This is an unrun candidate scenario within E-003, not a completed experiment or a separate experiment.

Investigate whether the system can retain both reports, track their contexts, propose checks distinguishing a faulty probe from a real temperature difference, and revise only the beliefs affected by new evidence. Specify the available checks and the expected outcomes before running it. Use the result to evaluate the candidate principles in [Architecture#Foundational axioms — unresolved](AXIOMS.md#foundational-axioms--unresolved).

## Proposed follow-up evaluations

- **E-007.** See [initial scientific ingestion](E-007.md#e-007-initial-scientific-ingestion) for the first bounded trial and [remaining gates](E-007.md#e-007-initial-ingestion-and-evaluation) for extensions.
- **E-003.** The [fictional battery scenario](ACTIVE-KNOWLEDGE-ACQUISITION.md#vehicle-battery-evaluation) extends the [consensus controls](#e-003-consensus-independence-test) to task applicability and unnecessary action. No planning run has occurred.

## E-006 — Software engineering as a learning domain

**Status:** Provisional proposal; no implementation or technology choice approved. **Hypothesis:** A domain-independent kernel can acquire programming knowledge, construct a semantic solution, use execution feedback to revise it, and retain justified discoveries that improve later work.

Software engineering is a candidate early domain because it offers formal constructs, explicit constraints, observable execution, automated testing, and opportunities for verification. Passing tests is evidence within their coverage, not proof that arbitrary requirements are satisfied. This is a proposed application of the general kernel, not a coding-assistant product definition.

**Proposed method:** Begin with bounded, explicit requirements. Supply documented instruction separately from task-specific answers. Have the learner represent requirements and relevant concepts, construct a semantic solution, compose and generate code, execute checks, analyze failures, revise the solution, and retain validated knowledge with provenance. Start with a restricted requirement interface rather than presuming general-purpose natural language.

**Controls and evaluation:** Compare performance before and after retained learning and against a no-retained-learning baseline. Use held-out tasks and counterexamples to test whether abstractions transfer beyond memorized solutions. Track requirement satisfaction, test coverage and failures, explanation quality, observations and search cost, and whether learned rules survive contradictory feedback. Identify all supplied language semantics, tests, tool capabilities, and teacher contributions. Confirm that solution construction and revision can proceed without an LLM at runtime. Fix success criteria, resource limits, and independent checks before running; no scores or results are reported here.

## Creativity and transfer evaluation

**Status:** Candidate extensions to E-004 and E-006, not completed experiments. Test composition, analogy, abstraction, and hypothetical alternatives on tasks whose exact solutions were not supplied. Evaluate usefulness and novelty against an explicit prior-knowledge baseline and check the result independently. Measure search cost and failed alternatives as well as successful output. Transfer learned constructs to another bounded domain before claiming a domain-independent capability. See the [kernel creativity hypothesis](COGNITIVE-KERNEL.md#creativity-as-a-capability-to-investigate) and [open evaluation questions](OPEN-QUESTIONS.md#q-010--creativity-and-long-term-capability).

## Console evaluation

**E-001 and E-003, console check, 2026-12-31.** Replicate the bounded score correction and probe dispute from run 3 to test the new interactive adapter. Use the same policies and inspection bound with Python standard library, fresh views and the [sample commands](../experiments/sample.txt). Require accepted → conflicted → rejected lead at 14:00 after correction, disputed below-zero and unknown alert before probe withdrawal, restored alert after withdrawal, and repeatable historical explanations. Also test new input combinations, invalid commands and reversals. Compare against kernel traces and rerun the original suite after sharing fixture definitions. No new empirical labels.

The initial console check passed 22/23 tests. A dispute at user-selected instant 9 gave the expected unknown alert but the explanation omitted the blocked route. The original fixture supplies F1 only at instant 1. The adapter must also supply a separate F1 instance per entered instant to distinguish missing rules from suspended premises. Repeat the same check after this change, including a negative reading alone at instant 9.

**Repeat outcome.** 23/23 passed (18 kernel tests and [five console tests](../tests/test_console.py)). The adapter now instantiates F1 for each entered instant. At instant 9 the negative range triggered the alert, opposing evidence blocked it, withdrawal restored it and reversal reproduced the dispute. The command replay showed the expected score correction and preserved the earlier conflict during inspection. This tests the adapter and its explanations within the fixture policies. It leaves the policy's real-world adequacy open.

## E-001 and E-003 stress evaluation

Pre-run plan, 2026-12-31. Extend the earlier console check to test restoration, historical views, flooding and independent support. Repeat discovery as a regression control. Use Python standard library, empty views, sample commands and synthetic gate, unique-value and chain policies. Expect exact signed judgments and replay equality, no unauthorized publication, no corroboration from declared copies and incomplete work before excess allocation. Measure final positive and negative support together, routes and inspections, elapsed wall time and exhaustion. Reproduce concealed dependence as a negative control. Compare zero-budget admissions before and after any accounting fix.

### Observations

Baseline discovery passed 23/23. Under the original counter, 1,000 distinct report IDs for one origin with no rules and budget zero produced zero inspections. Ordinary L2 nevertheless accepted the claim (0.015 s including history and query). L1 returned unknown (0.047 s), scanning 499,500 potential pairs by construction. A supplied rule also accepted a timeless version of an observed lead without an explicit time mapping. Both behaviors violated the intended bounds or scope. The first expanded test run stopped in the sample assertion with a missing test import. After correcting the harness, the final suite passed 30/30 in 2.315 s including the original cases. The exact-bound test now uses total work. It still requires failure one unit below completion, success at the boundary and an incomplete unseen-value query.

Run from the root with `python3 -B -m unittest discover -s tests -q` and `python3 -B -m experiments.console < experiments/sample.txt`. One console replay took 1.686 s wall time including startup and output. A separate timed Session.execute replay with output discarded took 1.646 s. Single local timings only.

At revision 56 the [sample](../experiments/sample.txt) retained **33 evidence reports and 23 audits**. The policy had 38 supplied ground rules plus six ordered uniqueness applications for three scores at 14:00. The two passes inspected 276 applications at this revision and spent 406 total work units. Across 56 published revisions the totals were 12,620 inspections and 16,982 units excluding additional read-only queries.

| Final trace | Signed propositions | Heads with an inference route | Direct and inferred routes | Inferred routes alone |
| --- | ---: | ---: | ---: | ---: |
| Conditional support | 24 | 14 | 42 | 14 |
| Warranted | 16 | 7 | 34 | 7 |

Count each stored route once per table, including back edges. The tables overlap. Counts describe the revision trace before query-specific domain expansion. At revision 28 the witness sustained the lead after score withdrawal. At 29 the cycle lost its final ground. Intermediate times remained unknown. At 52 twenty cold reports supported below zero. At 53 one contrary reading produced conflict and suspended the alert. Removing one duplicate at 56 left that dispute intact. The first sample instant stayed accepted.

| Synthetic control | Observed result |
| --- | --- |
| L1 copies | 10,000 same-origin reports consumed 10,000 work units with no passing pair. Adding one independent report exhausted 20,000 units atomically. Retry at 20,001 retained 10,000 inspectable pairs with zero rule scans. |
| Unique scores | 600 candidate values at one instant exhausted 1,200 units during generation. Spreading them across 600 instants completed at the same limit. |
| Long chain | 300 links exhausted 90,000 units. Default retry used 180,600 inspections. The final witness traced back through all 300 links. |
| Replay and access | Sixteen alternating corrections replayed identically. Reversed rule and evidence order preserved final support and warrants. Forged submissions, unauthorized edits and cross-view reads failed. |

### Interpretation and limits

The [kernel changes](COGNITIVE-KERNEL.md#first-executable-slice) close the measured zero-inspection admission gap and reject implicit time erasure. Exhaustion raised Incomplete before publication. Current queries were pending and explicit historical reads retained prior judgments. No new unexpected settled judgments appeared in the checked sample. The concealed common-feed control still provisionally accepted two supposedly independent accounts of one report. That failure survives because origin declarations are trusted. Route multiplicity measures alternative record combinations, not independent votes. The checks cover declared chains and simulated authority. They cannot verify objective reality, authenticate the caller or guarantee bounded memory. See [kernel stress tests](../tests/test_kernel.py) and [console checks](../tests/test_console.py).

## E-003 Consensus Independence Test

Pre-run plan, 2026-12-31. Inspired by *12 Angry Men*, challenge an apparent majority with one contrary observation. Repeat the prior stress suite as a regression control (30/30 baseline). Use empty Python views, one million work units unless constrained, fixed identities, signed gate observations, recorded origin declarations and a separate evaluator account of actual copying. Require conflict at 1, 20, 21, 100 and 10,000 repetitions, no independent pair from eleven relays, no weight for mere assent, unknown after loss of all grounds, and no settled live result on exhaustion. Compare overlapping and disjoint upstream sets, concealed coordination and later correction against historical judgments. Test one explicitly scoped universal by supplying a ground refutation rule and varying applicability. Check the live console and explicit historical views separately.

First expanded run: 35/37 passed. Both exhaustion fixtures assumed that adding an opposing report necessarily raised total work. Measured one reading at 184 units and the disputed pair at 134. A blocked premise removed a round of warrant propagation. Repeat using a batch larger than the record limit and a separate console instant that adds rules. Include protected conflict with two qualifying witnesses per side at the same five repetition counts.

### Observations

The original console raised KeyError for an incomplete score explanation at zero budget. Passing the latest tick explicitly also bypassed the live pending check. The repaired console gave incomplete for both summary and explanation after exhaustion, with the earlier acceptance available only in historical view. The kernel retry admitted the challenge and returned conflict. No partial revision settled the dispute.

After correcting the two exhaustion fixtures, 38/38 tests passed (Python standard library, 2.651 s). The unchanged 56-revision console sample replayed through the final withdrawal. Reproduce with the run 3 discovery command and [consensus controls](../tests/test_consensus.py).

| Reports from one origin | 1 | 20 | 21 | 100 | 10,000 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Below zero versus one contrary thermometer | C | C | C | C | C |
| L1 gate with independent corroboration on both sides | C | C | C | C | C |
| Probe work per revision | 134 | 172 | 174 | 332 | 20,132 |
| Probe support routes | 5 | 24 | 25 | 104 | 10,004 |

A separate cumulative probe replay appended only the missing copies at each step. Each trace inspected 104 applications of 24 configured rules. The last batch and query took about 0.107 s locally. At 10,000 the protected gate retained 10,000 positive report combinations sharing one other witness and one opposing pair. Repetition changed route count without resolving either conflict.

- **Testimony.** Eleven linked relays plus the original left the protected claim unknown. Agreement and opinion had no observation grant. One additional independent inspection yielded twelve routes, all requiring that inspector. Removing that inspection returned unknown.
- **Provenance.** The old representation accepted two distinct labels for composites AB and BC. Explicitly declaring shared B now leaves the claim unknown. Adding DE supported two disjoint pairs. A relay sharing E could not corroborate DE. Concealed copying still produced provisional acceptance. The checker withdrew the apparent second observation. A corrected copy restored its provenance while the claim stayed unknown. The earlier acceptance remained inspectable.
- **Counterexample.** A failed token without established membership at the inspection time left “all tokens passed” unknown. One applicable failure established explicit opposition through the supplied rule. An eligible positive assertion produced conflict. Auditing that assertion left rejection. Withdrawing the membership justification then left both sides unsupported.

### Interpretation

Consensus is neither necessary nor sufficient for objective truth. The conflict controls test resistance to repetition. Permissions represent externally assigned reporting roles. The kernel cannot detect an opinion disguised as an authorized observation. The finite counterexample uses a supplied implication for one tray and inspection. Applicability and explicit opposition are separate from withdrawing a justification. There is no automatic universal reasoning, automatic discovery of hidden copying or guarantee that declared disjointness establishes actual independence. Dependency set size and snapshot copies still affect costs outside the rule scan count.


## E-007 source comparison and inspection

[Open the record](E-007.md#e-007-source-comparison-and-inspection).

### E-007 inspector layout replay

[Open the record](E-007.md#e-007-inspector-layout-replay).

### E-007 inspector memory diagnosis

[Open the record](E-007.md#e-007-inspector-memory-diagnosis).

## Candidate units module

[Open the record](E-007.md#candidate-units-module).

## E-008 local knowledge lifecycle

**Pre-run plan, 2026-12-31.** Under D-006 use Python 3.15, the E-007 lock, temporary SQLite registries, synthetic RDF/XML and offline kernel controls. E-007 established bounded replay. This trial adds predecessor races, corruption, interrupted staging, validation, rollback, journal retry and selective source changes. Require identical canonical full builds, complete coverage, grounded scoped routes, no silent activation, one winner per predecessor and unchanged kernel expectations. Use the E-007 cores as replay controls. Inspect official UO base files for January 16, July 31 and October 12, 2026. Check prefix factors, obsolete IDs and spelling independently of release notes. Preserve uncertainty, exclude UO from inference and record network gaps separately. No timing target.

### Local trial and controls

**First run, 2026-12-31 local time.** Follow the [runbook](KNOWLEDGE-OPERATIONS.md#normal-operation) with the [two pins](../experiments/e007/manifest.json) in a fresh registry. Build with PYTHONHASHSEED=17 and replay and validate with seed 91. To reproduce the removal control, save the same schema 1 lock with only the first source to an ignored file. Verify that file and use its returned lock for the second build. Activate the subset after validation, restore the original via rollback and replay the subset again.

Python 3.15.2, RDFLib 7.2.1, pyparsing 3.2.5. Both seeds reproduced the original E-007 Silver file byte for byte. Its SHA-256 was `fa5ef16f58cdc0317c0effc15d4623fa3a1703f0e0e765ac0158460728ae7462`.

| View | Supported | Metadata | Deferred | Review conclusions |
| --- | ---: | ---: | ---: | ---: |
| BFO | 122 | 252 | 641 | 121 |
| RO | 69 | 129 | 321 | 25 |

**Observed.** All 1,534 triples were accounted for. The two isolated views exposed 240 routes. Retrying the publication run returned the first receipt. The subset impact walk visited 2,162 IDs including roots and predecessor records. Three events recorded first activation, subset activation and rollback. Historical replay retained event 3 with both original cores active. Both live validation runs executed all 38 kernel controls. Editing the compiler profile during development caused an earlier registry’s replay to fail closed. The final trial used a fresh registry.

**Fault controls.** [Local tests](../experiments/knowledge/test_lifecycle.py) use a temporary registry per case. Mocked successful regression receipts isolate transaction behavior. Other tests inject control failure, missing dependencies, byte corruption, conflicting requests, independent SQLite writers, interruption before activation and a lost response after commit. Recovery used process locks and the SQLite journal. Physical power loss and database corruption remain untested.

### Historical Units Ontology comparison

GitHub discovery succeeded for BFO and [UO](https://github.com/bio-ontology-research-group/unit-ontology/releases). Five UO releases yielded four stable publication intervals of 962.231, 6.888, 196.772 and 71.979 days. GitHub published the July tag on August 1 UTC. The RO scan hit the public API quota. The reviewed RO pin remained available offline.

Acquired three complete publisher base files from resolved commits, checked Git blob identities and SHA-256, then independently fetched them again from the [review pins](../experiments/knowledge/uo-review.json) in an empty directory. Each RDF/XML graph contained 7,352 triples and zero declared imports. January lacked a license in the inspected header fields. Restrict that file to local review pending rights verification. Credit Units Ontology contributors and preserve [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for July and October.

| Publisher release | Pinned base file | Original SHA-256 |
| --- | --- | --- |
| [v2026-01-16](https://github.com/bio-ontology-research-group/unit-ontology/releases/tag/v2026-01-16) | [8feadc3686](https://raw.githubusercontent.com/bio-ontology-research-group/unit-ontology/8feadc3686020c87a862b375c7d22a5f34d8fb39/uo-base.owl) | `9e00af47cc51fcb2b017014f3ee58d5292b80a3fdb1e0a70672ac45904f887dc` |
| [v2026-07-31](https://github.com/bio-ontology-research-group/unit-ontology/releases/tag/v2026-07-31) | [c706cc712a](https://raw.githubusercontent.com/bio-ontology-research-group/unit-ontology/c706cc712ae884d72642bb2b70f917e37511f269/uo-base.owl) | `09e665d10a57825cee7dacf7670799c80cc11d19f60a93e810a76d7f0593be2b` |
| [v2026-10-12](https://github.com/bio-ontology-research-group/unit-ontology/releases/tag/v2026-10-12) | [311f3d2224](https://raw.githubusercontent.com/bio-ontology-research-group/unit-ontology/311f3d222444fcf8adf032dfa58f3c1b55bd22af/uo-base.owl) | `eabe138c8228962e2160f7c1735cb9a3fc21e0bf257f378c4709d1d6864d107b` |

**January → July.** The report flagged 16 affected terms including header context and four new named subjects. No named subjects disappeared. The files confirmed these changes from the [July notes](https://github.com/bio-ontology-research-group/unit-ontology/releases/tag/v2026-07-31).

- UO:0000297 and UO:0000298 changed their factors from thousand and hundred to thousandth and hundredth. The identifiers and labels survived.
- UO:0010009 changed its label from milli to millidalton. Its definition now describes a thousandth of a dalton. Matching only the old label would conflate it with the prefix.
- UO:0010048 already carried a true deprecation flag in January. July added the obsolete label and IAO:0100001 replacement pointing to UO:0000039. The old subclass edge to UO:0000006, enumerated equivalence and named individual declaration disappeared. Keep the old structure for historical interpretation. Review the replacement’s scope before reuse.

**July → October.** Four affected terms, zero named additions or removals. The one changed named definition was UO:0000326 (centiMorgan). Its spelling correction agrees with the [October notes](https://github.com/bio-ontology-research-group/unit-ontology/releases/tag/v2026-10-12). Annotation structures also changed. Equal triple counts masked both sets of changes.

**Limits and negative results.** Two early comparison runs were interrupted during expensive anonymous graph work. Canonicalizing connected anonymous components separately and preserving multiplicities made these comparisons tractable. No result establishes equivalence of the full theories, conversion validity or scientific admission. No UO claims entered a kernel view. Continue with the [role-separated study](E-007.md#candidate-units-module).

### Final regression check

On the same local checkout, standard discovery under `tests` passed 38/38. The E-007 ingestion, semantic comparison, inspector and lifecycle suites passed 44/44 combined, including 21 lifecycle checks. Both checks used the pinned E-007 packages. The [offline operator example](KNOWLEDGE-OPERATIONS.md#normal-operation) also ran as separate CLI processes against a fresh temporary directory through event 3. The control in this second walkthrough reused both cores to isolate event lineage. The first trial used a one-core successor. Both ended with the original active manifest.

## E-009 role-separated units

**Pre-run contract, 2026-12-31 local.** Follow the [E-007 screen](E-007.md#candidate-units-module) with [E-008 publisher pins](../experiments/knowledge/uo-review.json) in January, July and October order. Test whether separating two uses of one identifier recovers bounded class paths lost under mixed-role quarantine. Use the original E-007 compiler and unchanged kernel, with only explicit source testimony and scoped subclass transitivity. Run offline using the pinned E-007 packages in an isolated view per file. Preserve the local publication event.

**Negative controls first.** Require zero false warrants. Unknown (U) is distinct from explicit rejection. Stop on digest, header, import, role, closure or accounting failure. Reject mixed-release inputs and individual endpoints before grounding.

1. For both metre and centimetre require unknown for reversal of length inclusion, mutual subclass, base status for centimetre and any individual in a class slot. Withhold mass, physical object, measured bearer, measurement episode, and conversion in both directions. Similar text or a duplicated definition must add no independent ground.
2. Remove the shared metre-based → length premise by audit. Both length paths must lose warrant while the direct metre → base and length → unit controls survive. Inspect the original explanation at its own revision. Require full-rebuild agreement after removal.
3. Keep the corrected prefix definitions, obsolete UO:0010048 and replacement UO:0000039 outside the six-term class universe. An unlicensed replacement, label collision, class/individual swap, incoming anonymous use or copied annotation must never grant a new edge. Test missing declarations, altered source bytes and extra dependencies. Require a recorded exclusion for every omitted reference.
4. Retain the six IRIs 0000000, 0000001, 0000008, 0000015, 0000045 and 1000008. Inspect incident anonymous structures including lists, declare the exact five allowed named edges from the screen and freeze the manifest before execution. Stop if extraction needs over 120 classes. No chemical import, alignment, conversions or wider trial.

**Positive controls.** Expect both unit classes to reach length and unit, and metre to reach base. Require the ordered premises, rule IDs and release-specific evidence for each derived claim. Compare the original output and the role-separated projection on the same slice, then compare all three views for drift. Require deterministic replay under seeds 17 and 91. Record all discrepancies, limits and commands before interpreting outcomes.

**Boundary inspection before grounding.** Each source contains a sixth named edge, base unit → unit. The initial screen described five. Keep the sixth as a held-out observation in the primary projection and test its addition separately. The [frozen extractor](../experiments/e009/module.json) retains every touching triple and closes over anonymous neighbours in either direction. Its 73 external declared classes are inspection context only. The two prefix restrictions refer to centi. The obsolete identifier and replacement remain historical controls. Require an unsupported query outside the six classes to be refused at the adapter boundary. For well-typed pairs inside it require the kernel’s U for missing grounds. Historical replay is confined to local review.

### E-009 first local run

**Observed, 2026-12-31.** Used the E-008 local objects offline, the [six-class adapter](../experiments/e009/module.py) and the original E-007 interpreter, grounding, kernel and witness traversal. Python 3.15.2, RDFLib 7.2.1, pyparsing 3.2.5. Both [replays](../experiments/e009/README.md) produced the same complete report with hash seeds 17 and 91.

- Extraction plan identity `sha256:98d270c456af549a0033bb819a12e8b8c8ab96acfaf81e3ce4c35a0ce3e03630`
- Local report SHA-256 `9cf3409ed79a093cd12bdd7d3a50e5ee7a06edec051bc43feb60983ad9c84b69`

**Boundary.** Each 7,352-triple base graph supplied 196 incident triples. The inventory recorded 34 anonymous nodes, 95 other IRIs and 73 external class declarations. Six focal plus 73 external classes fit the 120-class inspection bound. Only six entered the classification domain. Of the 196 records, 100 describe anonymous context, 67 are external references, 15 are annotations, eight are declarations, five are input edges and one is held out. The other 7,156 graph triples stayed outside the extraction. Only the published artifact and this boundary together can support wider review.

**Baseline and role gate.** The original E-007 interpretation quarantined three of the five subclass assertions because metre and centimetre each have both roles. The original bounded view rejected all four target queries outside its class domain. Its metre-based → unit control succeeded. The experimental interpretation distinguished six class handles and two individual handles, each tied to a release, source IRI and declaration. It used the explicit named subclass position to select the class handle. Neither individual supplied class evidence.

| Condition per publisher file | Warranted | Unknown | Interpretation |
| --- | ---: | ---: | --- |
| Five direct reports only | 5 | 31 | The desired multi-hop queries await a rule. |
| Scoped transitivity | 10 | 26 | Five new paths including both target lengths and both target units. |
| Add held-out base unit → unit | 11 | 25 | The sixth direct report adds one settled pair. Metre already reached unit. |
| Inject copied wording into centimetre | 10 | 26 | Same five edge reports, same outcomes. |
| Audit metre-based → length away | 4 | 32 | The removed report and five dependent judgments lose warrant. |
| Clean rebuild omitting that report | 4 | 32 | All 36 answers matched the audited view. Historical revision 1 still returned 10 warranted pairs. |

**Explanation check.** For example, centimetre → unit uses centimetre → metre-based, metre-based → length, and length → unit. Each of the four target explanations needed the shared parent. After withdrawal, metre → base and length → unit still held. The two units still reached their family. The result depends on holding out base unit → unit and deferring restrictions. Reinstating the held-out edge would provide another path to unit for metre. An unknown answer in this trial is an absence of grounds in the selected fragment.

**Negative controls.** Each release passed the full ordered six-by-six query matrix, including reversals, self-pairs, mutual inclusion and centimetre → base. No contrary or conflicting classification appeared. The six diagonal pairs were unknown because the control omitted reflexivity. The adapter rejected four individual-slot substitutions and seven external targets including mass, object, event, bearer and obsolete/replacement IDs. The policy refused four additional conversion or measurement predicates. Cross-release claims, mixed views, bad bytes, missing declarations, historical deprecation and changed dependency inventory were exercised by the [fixtures](../experiments/e009/test_units.py). All classifications were temporary. The local two-core registry stayed at event 3.

**Historical controls and follow-up.** The [E-008 changes](#historical-units-ontology-comparison) survived in the full files. The January → July definition digests changed for UO:0000297, UO:0000298 and UO:0010009. The July → October change concerned UO:0000326. UO:0010048 retained deprecation while losing the old named individual declaration, enumeration and parent. The replacement reference remained outside the trial. **Post-run observation:** all three 196-triple slices were isomorphic. Two anonymous restrictions reach centi (UO:0000298), but the slice stops before its corrected definition. The added follow-up test checks both the stable slice and the differing external literal. A stable class result cannot certify that a cached conversion is current.

**Failures and corrections.** The first grounded harness omitted the row kind expected by the bridge. The next attempt treated a domain error as an unknown answer. A copied-annotation control also compared synthetic and publisher IDs directly, so a legitimate scope change tripped the check. Corrected the record envelope, counted out-of-domain separately and compared named premise pairs and evidence counts across scopes. The six initial negative fixture groups passed before the first grounded run. Final suites passed 38/38 kernel and console controls and 53/53 ingestion, semantics, inspector, lifecycle and units checks, including nine E-009 tests. The second seed checks determinism of the ledger and proof choice.

**Limits.** This isolated finite projection tests explicit named edges and one transitivity rule. It omits entailments from anonymous axioms, enumerations, identity, property restrictions, instance membership and external definitions. A refused query measures vocabulary protection only. The compiler and fixtures share the reviewed manifest, so independent semantic review remains open. The experiment establishes no conversion, measured quantity, physical alignment, publisher independence or general OWL equivalence. Retain January source data and derived ledgers locally pending rights verification. [Q-015](OPEN-QUESTIONS.md#q-015--ontology-boundaries) remains open.

## E-010 quantities and exact conversions

**Pre-run contract approved under [D-007](DECISIONS.md#d-007--e-010-contract-and-review-authority).** [M-03](STATUS.md#master-roadmap) · [Q-015](OPEN-QUESTIONS.md#q-015--ontology-boundaries) · [scientific admission](FOUNDATIONAL-WORLD-MODEL.md#what-belongs-in-a-baseline). [D-008](DECISIONS.md#d-008--automated-e-010-review) authorizes implementation and execution. Apply automated evidence review to every revision without human signoff. The tables specify expectations. See the [observations](#e-010-first-local-run) for results.

**Hypothesis.** A finite, explicitly reviewed dependency set can license exact length conversions and suspend affected answers when an external definition changes, even if every class answer stays fixed. The [E-009 observation](#e-009-first-local-run) motivates this test. A stale answer or a conversion supported only by classification falsifies the hypothesis for this fixture.

### Evidence and authority

| Source | Permitted use in this trial |
| --- | --- |
| [BIPM SI Brochure, ninth edition](https://www.bipm.org/en/publications/si-brochure) and [prefix table](https://www.bipm.org/en/measurement-units/si-prefixes) | Normative reference for the metre and the exact decimal prefix centi (c), 10⁻². Freeze the applicable edition and table entry independently of the UO extraction. |
| QUDT [Length](https://qudt.org/vocab/quantitykind/Length), [M](https://qudt.org/vocab/unit/M) and [CentiM](https://qudt.org/vocab/unit/CentiM) | Check kind, dimension vector, reference unit and multipliers 1 and 0.01 in one pinned release. Review each correspondence to a UO role. Shared SI ancestry counts once. |
| [Units Ontology pins](../experiments/knowledge/uo-review.json) and [E-008 comparison](#historical-units-ontology-comparison) | Supply historical assertions and the dependency under test. Require a reviewed reading of each literal. Labels, class paths and copied annotations alone cannot license a factor. |
| JCGM VIM [precision](https://jcgm.bipm.org/vim/en/2.15.html) and [uncertainty](https://jcgm.bipm.org/vim/en/2.26.html) | Distinguish agreement among repeated measurements from uncertainty attached to a reported result. |

Before an authorized run, follow the [run protocol](#recording-a-run). Freeze a dated plan with environment, tool versions, limits, input fixtures, expected answers and independently prepared reference values before inspecting outputs. Pin original bytes, edition or release, retrieval time, rights, SHA-256, dependency closure, statement locations and reviewer decisions. Keep January local pending rights clearance. If a required source cannot be verified, record the blocked case. Never substitute a live lookup during replay.

Separate three questions in the evidence record. **What did the publisher say?** Preserve each dated literal and attribution, including errors. **What defines the SI scale?** BIPM supplies the normative definition. **Does this release correctly represent it?** Evaluate that objective claim separately for each mapping. Record support, opposition and disposition at each revision. An erroneous UO assertion defeats that correspondence alone. Independent SI grounds survive. Group reports by original source and shared derivation. Copies and common ancestry supply no extra independent votes.

### Quantity and measurement contract

- A **quantity** is a property of a specified bearer, such as a rod’s length under stated conditions. Its **magnitude** is the extent of that property. A **reported value** expresses an estimate using a number and unit. A **measurement event** is the act that produced the report. Distinguish unit classes, individual designations and physical bearers.
- A unit may serve several kinds. Select the kind explicitly for each request and verify its approved relationship to **both** units. Admit only length in metres and centimetres, plus one isolated synthetic length control. Verify each dimension vector (length exponent one, all other SI exponents zero) and each approved link to the same reference unit. Equal vectors, matching labels or a unique listed kind cannot select the kind.
- Require observation ID, bearer, property, time and conditions, method or instrument, reporting source and value. Preserve the original spelling and context. Record missing uncertainty as unknown. **Resolution** describes the reported distinguishable increment. **Uncertainty** characterizes dispersion attributed to the measurand. Neither follows from decimal places. Preserve type and coverage metadata. Comparisons require the same measurand and compatible context.
- Transform absolute standard uncertainty and explicit resolution by the absolute ratio. Transform interval endpoints separately. Reject negative uncertainties, reversed intervals and negative physical lengths, including negative length bounds. Signed displacements are outside the trial. Preserve the observation ID and original grounds across representations. Exclude statistical inference, propagation across observations, inferred significant digits and claims that conversion improves precision or makes a measurement exact.

### Knowledge-driven arithmetic

Evaluate both scoped mappings before arithmetic. Obtain every positive rational scale exclusively from its accepted evidence and reviewed reference relationship, including the reference unit’s own mapping. For scales expressed in the same reference, compute **y = x × scale(source) / scale(target)**. Reverse by exchanging units. Require the same evidence gates for identity and zero. Prohibit unit-specific branches, embedded factors, symbol-based defaults and fallback to an independently known SI answer when the requested UO mapping fails.

Parse finite decimal strings and integer fractions exactly. Reduce to coprime integers with positive denominator and zero as 0/1. Preserve exact fractions through comparison and round trips. Exclude implicit rounding, approximate scales, offsets, nonlinear transformations, compound units, temperature conversions, general OWL reasoning and production infrastructure.

Keep independently prepared expected outputs and comparison logic outside the evaluator and its inputs. After freezing the evaluator, supply a previously unseen opaque unit ID with a reviewed fixture definition of 7/13 metre per unit, explicit length selection, dimension evidence and reference approval. Only the fixture supplies this relationship. Apply the same operation without changing code. This definition has authority only in its synthetic view.

### Evaluation dispositions

Report one disposition per request, with the first decisive check and all available contrary grounds. These are trial outcomes outside the kernel. Preserve underlying kernel judgments, including explicit rejection. Only **accepted** requests may return a numerical result. Keep source literals and diagnostic evidence separate from answer payloads.

| Disposition | Decision rule |
| --- | --- |
| Invalid | Malformed input, impossible report or violated input contract. |
| Out of scope | Well-formed request outside the permitted domain or operation. |
| Incomplete | Integrity, resource or interruption prevents a required check from finishing. |
| Conflicting | Completed checks expose incompatible relevant assertions. Suspend the affected mapping. |
| Unknown | Completed checks lack required grounds or current approval. |
| Accepted | All applicable checks pass for the exact claim, view and revision. |

### Correction and dependency test

1. Reuse the [frozen E-009 manifest](../experiments/e009/module.json) and [boundary control](../experiments/e009/test_units.py). Keep the five premises, role separation, held-out edge and 196-triple view fixed per release. Compare all 36 class answers against the recorded baseline. The new variable is access to external evidence in an isolated conversion review.
2. Trace both centimetre (UO:0000015) restrictions, one within the equivalence intersection and one under subclass, through `has_prefix some` to UO:0000298. Record each path separately and follow the same-release IAO:0000115 definition outside the slice. Require both paths and one unambiguous definition. Count the shared definition once. A missing path or definition suspends the mapping.

Automatically issue a scoped grant only after verifying the pins, role paths, literal, selected kind, dimension, reference and scale agreement. Withhold affected results on missing or conflicting grounds and reconsider automatically on revision. Bind each grant to the versioned evidence policy as reviewer, authority, scope, revision and the exact versions and digests of its dependencies. Include source closure, both paths, external literal, role mappings, selected kind, vectors, reference links, scales, ancestry, policy and rules. Bind derived answers additionally to query, observation and approval IDs. Check for new opposition as well as withdrawn grounds. Any relevant revision removes current access to dependent results before reevaluation, even when the numerical scale survives. Preserve prior views for authorized historical replay.

| Stage | Expected disposition and evidence |
| --- | --- |
| January | **Accepted** as history that UO stated 100 and **accepted** that SI defines centi as 1/100. **Accepted** finding that January misrepresents SI. **Conflicting** for conversion via that mapping. Retain the original assertion and adverse judgment. |
| July | **Unknown** pending review despite the unchanged slice. After automated review against BIPM and QUDT, **accepted** for both directions and the measurement below. Retain actual answers and proofs. Repeat identical requests through the same reuse path and demonstrate **accepted** hits by result ID and zero fresh arithmetic evaluations. |
| Synthetic reversal R1 | Fork July with its own valid manifest, synthetic origin and fresh digest. Change only the external definition to January’s text. Before recomputation, query the populated reuse path in the revised view. Require **unknown** pending review with zero stale answers in either direction or the converted report. After evaluation require **conflicting**. SI definition, metre identity and unchanged class controls remain **accepted** in their own scopes. Historical July replay remains **accepted**. |
| Synthetic restoration R2 | Restore July wording in a new revision. Prior automated grants and cached results give **unknown** until fresh review and evaluation. Require **accepted** original values with R2 grounds. Rebuild R2 from pinned bytes and identical review records with no prior derived state. Compare every disposition, value, dependency and canonical explanation, including unaffected cases. |
| Corrupt copy | Alter bytes under the original digest. Require **incomplete** at integrity verification, no reuse and no semantic revision. Isolate the copy. Verify recovery from intact pins against a clean rebuild. Expect **accepted** after verified recovery of approved July. |
| October holdout | Despite the centiMorgan change, verify unchanged centi. **Unknown** until release-specific review, then **accepted** with July’s ratio and October provenance. |

Repeat from the populated July view in separate branches. Revise only one dependency at a time, holding the factor fixed. For each row require **unknown** on attempted reuse before renewed evaluation, then the indicated result. Restore each branch under a fresh review and require **accepted** agreement with a full clean rebuild. Leave unrelated metre identity **accepted** throughout.

| Single change to the centimetre mapping | Expected after evaluation |
| --- | --- |
| Withdraw the selected length association while retaining another kind | **Unknown**. No automatic substitution. |
| Replace the unit’s dimension vector with a verified time vector against the length requirement | **Conflicting**. |
| Withdraw its approved reference-unit relationship | **Unknown** even with an unchanged multiplier. |
| Change only the review revision and present the former grant | **Unknown** until the policy verifies the exact revision. |

### Test cases and expected outcomes

Exercise each variant independently with otherwise approved inputs. Values here belong to the external comparison record.

| Case | Expected disposition and result |
| --- | --- |
| Exact definitions and identity | **Accepted**. 1 cm → 1/100 m, 100 cm → 1 m, 1 m → 100 cm, 0 cm → 0 m. Identity preserves value and unit. |
| Fraction and decimal | **Accepted**. 1/3 m → 100/3 cm → 1/3 m. 0.1 cm → 1/1000 m. Exact normalized equality on return. |
| Unfamiliar unit | **Accepted**. 13 synthetic units → 7 m → 13 synthetic units. Remove the scale evidence and expect **unknown**. |
| Kind selection | **Accepted** for explicit supported length despite additional kinds. Omitted selection is **invalid**. Length → time, length → mass and an unapproved different kind with length dimensions are **out of scope**. Keep these controls outside the six-class view. |
| Reported measurement | **Accepted**. 12.30 cm with standard uncertainty 0.05 cm and resolution 0.01 cm gives 0.1230 m, standard uncertainty 0.0005 m and resolution 0.0001 m. A separate [12.25, 12.35] cm interval gives [0.1225, 0.1235] m. |
| Reporting limits | **Accepted** conversion with unspecified uncertainty marked unknown. Claims of exact physical equality or improved precision are **out of scope**. |
| Measurement validity | **Invalid** for negative standard uncertainty, reversed endpoints, negative physical length, missing bearer, missing time, absent conditions or neither method nor instrument. Signed displacement is **out of scope**. |
| Observation identity | **Accepted** for the same event reported consistently in both units, counted once. Incompatible values for the same event are **conflicting**. Comparing different bearers or incompatible conditions is **out of scope**. |
| Input validation | **Invalid** for a class in a unit slot, ambiguous symbol, zero denominator, nonfinite input or nonpositive scale. Unknown unit is **unknown**. Offset conversion is **out of scope**. |
| Mapping evidence | **Unknown** for each missing restriction separately, omitted definition, withdrawn mapping or label alone. Mixed releases violate the manifest and are **invalid**. A contradictory multiplier is **conflicting**. |
| Source dependence | **Accepted** with unchanged value and support count after copying an approved annotation or adding a report derived from the same source. **Unknown** if copies alone replace the required original evidence. |
| Interrupted evaluation | **Incomplete** if stopped before required checks finish. A clean retry on approved July inputs is **accepted**. |

### Justification and acceptance criteria

Keep arithmetic in an isolated research view outside the [finite kernel](COGNITIVE-KERNEL.md#first-executable-slice). Preserve existing scoped admission, protected revision, full rebuilding and historical explanations. Distinguish malformed or out-of-domain requests from missing support and conflicting reports. Keep [D-006](DECISIONS.md#d-006--knowledge-pipeline-lifecycle) controls in force. Use offline copies with immutable manifests and operator gates. Leave the active registry, publication history and kernel rules untouched.

For every answer or refusal, retain the query, view and revision, input record, evidence IDs and exact source locations, both paths where applicable, mapping and policy versions, reviewer, kind and dimension checks, factor direction, exact intermediate values, uncertainty treatment and final reason. Include missing or opposing grounds. Bind reuse to all dependencies, including external definition digests. Record the earliest failed check for a refusal.

Accept the bounded trial only if all of the following hold.

1. Every table case and correction stage matches its expected disposition. Inspect the evaluator for embedded mappings and access to expected answers. Require the unseen unit to pass unchanged through the generic operation and lose authorization when its mapping is removed. All licensed values and round trips equal the independent rational oracle exactly. Zero unauthorized numbers, false precision claims or unexplained answers.
2. All 36 primary class answers per release match E-009, including ten warranted pairs. Preserve the four warranted pairs under the existing withdrawal control. Both prefix paths are traceable in each intact publisher view. Identify the missing path in each removal control.
3. Document actual reuse hits, subsequent denied lookups before reevaluation and fresh evaluations after review for every changed dependency. Require zero stale results and zero approval transfers across revisions. Distinguish artifact failure from semantic conflict. Preserve SI grounds and historical dispositions. Historical replay preserves the original answer or refusal. Fresh rebuilds match the revised view, including unaffected controls.
4. Two offline runs with hash seeds 17 and 91 produce byte-identical canonical judgments and justifications for fixed inputs, excluding run metadata. Existing kernel, ingestion, inspection, lifecycle and E-009 regression suites pass. Baseline manifest and activation history agree before and after.
5. Record counts, mismatches, blocked cases, hashes and artifact locations under this ID. Any failed criterion fails acceptance. Missing mandatory evidence leaves the trial incomplete. Success would cover only this length fixture. [Q-015](OPEN-QUESTIONS.md#q-015--ontology-boundaries) stays open for broader dependency boundaries and scientific admission.

### E-010 first local run

**Plan recorded 2027-01-01 UTC before evaluation.** Python 3.15.2, RDFLib 7.2.1 and pyparsing 3.2.5 on the local Mac. Reuse the E-009 ledger and verified UO bytes to isolate the effect of the external prefix dependency. Compare the first two releases before the October control. Limit extraction to the two paths, one literal and the [pinned references](../experiments/e010/pins.json). Keep web artifacts local for research. Use the table values as the independent oracle with a separate driver. Require all controls above, two offline seeds and one regression pass. Compare the isolated registry history and subset digests before and after. Record mismatches separately from interpretation.

**Implementation and replay.** [Source extraction](../experiments/e010/evidence.py) uses Poppler pdftotext 26.11.0, RDFLib and the E-009 role boundary. [D-008 review](../experiments/e010/review.py) checks a bounded set of [literal readings](../experiments/e010/readings.json), the SI prefix row and QUDT 3.5.5 relationships. The [driver](../experiments/e010/trial.py) supplies the independent expected answers and [synthetic control](../experiments/e010/fixture.json). A policy grant is local to its evidence record. Unsupported wording stays unknown. No owner action is required to process the next revision.

Use the [E-009 environment and local objects](../experiments/e009/README.md) at `.e007/e008-final` with its original ledger at `.e007/e009/seed-17.json`. Place each [reference](../experiments/e010/pins.json) in `.e007/e010/pins/` under its manifest key. The trial verifies each digest offline. Keep original bytes and reports local, including the January material. From the repository root use fresh output names.

```sh
PYTHONPATH=.venv/lib PYTHONHASHSEED=17 python3 -B -m experiments.e010.trial .e007/e010/replay-17.json
PYTHONPATH=.venv/lib PYTHONHASHSEED=91 python3 -B -m experiments.e010.trial .e007/e010/replay-91.json
cmp .e007/e010/replay-17.json .e007/e010/replay-91.json
```

**Observed, 2027-01-01 UTC.** The initial development pass exercised 162 queries. After tightening dependency binding, isolating fixture authority and checking fresh arithmetic counts, repeated the same cases for the two prescribed seeds. Each final run matched all 162 dispositions and four observation comparisons. There were 67 accepted, 56 unknown, 15 invalid, 10 conflicting, seven out of scope and seven incomplete. All 95 refusals omitted numerical results. Zero mismatches, blocked cases or stale results. The interruption and damaged-copy controls were expected incomplete responses.

- January’s literal supplied 100 and conflicted with the SI prefix. The independent SI definition and metre identity survived. July and the October holdout independently passed the policy for their releases. All 36 ordered class answers per release matched the E-009 ledger, with ten warranted pairs and four after withdrawal. Both prefix paths reached one definition.
- Three July cache hits served forward, reverse and observation requests without arithmetic. R1 denied all three before renewed review and then reported conflict. R2 restored exact results after fresh review. Rebuilt explanations matched the restored views. Separate kind, vector, reference and grant revisions prevented stale reuse. Corrupt bytes failed integrity review. The synthetic 13 → 7 → 13 round trip passed and removing the multiplier withheld the answer.
- Both local ledgers `.e007/e010/review-{17,91}.json` were byte-identical. SHA-256 `4c26b94435203e06ba169997f9c0fdd6975a7c86e3bb13cf3af04c75119686ac`. Pin manifest SHA-256 `ec20c3e1ea6ad56a5dce86c83409f018adacd290eaccd9dd129ce61f984c4f81`. The ledger connects query grounds to records by digest. Registry history and subset manifest digests matched before and after. Regression suites passed 38/38 kernel and console checks and 53/53 pipeline, semantics, inspector, lifecycle and unit checks.

**Interpretation and limits.** The trial met its bounded criteria. The extracted class graph alone missed a consequential correction. Following the external definition allowed automated review to reject one mapping while retaining independent knowledge. The SI and QUDT readings share ancestry. The synthetic reversal changes a projected record in memory. The trial assumes pinned correspondence rules and a small vocabulary of literal readings. It leaves [Q-015](OPEN-QUESTIONS.md#q-015--ontology-boundaries) open for additional expressions and kinds. No conversions were published.

## E-011 reusable scientific Silver

**Pre-run contract, 2027-01-01 UTC.** M-03. Test whether the [E-009](#e-009-role-separated-units) roles and [E-010](#e-010-first-local-run) correction survive integration with a reusable scientific store. Replicate those controls to test persistency, source change and fresh-process reasoning. Retain the two independent core views. Use Python 3.15.2, RDFLib 7.2.1 and pyparsing 3.2.5 in a separate local registry. Pin the complete UO release and historical base views, QUDT 3.5.5 unit import closure and BIPM SI tables. Record missing evidence and license restrictions. Keep January local.

**Resource gate.** Publisher inventory found an 11,433,808-byte archive. A preliminary read of the 4,108,274-byte unit module yielded 86,859 triples in 0.82 s. The nine selected QUDT modules peaked near 211 MB in a shared parsing process. For this pinned profile cap transfer at 12 MiB per archive, individual members at 5 MiB and 100,000 triples, and the selected graph closure at 200,000 triples. Retain the original Bronze and E-007 guards for their own inputs. Measure wall time, high water memory and unique persisted bytes.

**Gate.** Account for every selected artifact, import, triple and deferred construct. Require exact SI arithmetic with independent controls of 100 cm = 1 m, 1 km = 1000 m, 1 g = 1/1000 kg and 1 ms = 1/1000 s. Hold out at least one additional prefix. Reject missing evidence, incompatible kinds and dimensions, affine, nonlinear, synthetic, obsolete, corrupt and ambiguous requests. Require zero unauthorized answers or silent omissions. Change January to July, trace impacted records, deny stale reuse, compare fresh and restored judgments with complete offline rebuilding, and retain rollback and history. Run the existing regression suites. Report acquired, evaluated, rejected and unresolved coverage separately. Publication is local experimental Silver only.

**Profile amendment before building.** Use the complete publisher OWL distribution as the single QUDT graph. It includes units, kinds, prefixes, systems, dimensions and schema. Its declared imports are VAEM and SKOS. The separate Turtle modules redirect into SHACL and user testing. Keep those bytes in the archive, outside this OWL view. The 6,982,142-byte combined graph measured 134,411 triples and 237,731,840 bytes peak RSS during inspection. Allow only this digest a 7 MiB and 150,000 triple ceiling. Use exact pinned lengths for smaller inputs. Bind HTML SI base and decimal tables by digest. Replicate the class matrix for replay after extracting reusable role and arithmetic operations. Hold out micrometres with one million per metre.

### E-011 initial integration

**Development findings, 2027-01-01 UTC.** A preparation probe exposed incompatible core cache layouts. A readback caught an unbound catalog and a shadowed release identifier. Corrected staging and binding before testing publication. The first revision attempt found missing historical context on withheld answers. Corrected the receipt. The next isolated registry reached event 5 and matched the transaction controls. Replay with a different process seed failed. The named statement ledgers agreed, but 524 subject descriptions had order differences. The replay gate withheld equivalence. Preserve the run under `.e007/e011/integration`.

### E-011 offline release check

**Replication contract, 2027-01-01 UTC.** Repeat the [initial integration](#e-011-initial-integration) once with canonical statement order feeding descriptions. Use the same pins, local environment and gates. Build with hash seed 17. Require identical content in a separate offline replay with seed 91 to rule out shared in-process order. Keep the new event history separate. Verify deterministic clean historical reasoning, a correction, stale view refusals, activation, impact and rollback. Abort on missing candidates, failed validation or unexplained digest drift.

**Observed.** In the separate local registry `.e007/e011/release`, three exact rebuilds and the existing validation controls passed. Five activation events selected January, July, January, July and October in that order. The isolated active event is 5. The original E-008 registry served only as an object cache. Independent offline replay with seed 91 matched the seed 17 active manifest and core Silver stream. Local-only details are in `metrics.json` beside the history. See [operating instructions](KNOWLEDGE-OPERATIONS.md#scientific-replay).

**Additional coverage question, registered before the scan.** Beyond the representative revision queries, will any stored unit silently yield a number under a different kind? In a new offline process, request one unit of each selected vocabulary ID under each of the six recognized kinds against that kind’s reference. Check each allowed scale against the raw publisher multiplier under the exact scope and require no output fields for every other combination. Require no E-009 or E-010 module loads. This expands refusal coverage beyond the revision sample without redoing acquisition or compilation.

**Acceptance result.** The first registry scan covered 17,670 requests. Use the same matrix once through the packaged [scope control](../experiments/knowledge/science/controls.py) to verify that the replay procedure preserves every decision and its order. Compare its canonical file against the independent scan. The multiplier comparison tests persisted fidelity and refusal scope. The predeclared SI examples test the scale definitions separately.

The two pair ledgers matched byte for byte. The reader admitted 55 kind-scoped mappings and withheld 17,615 requests. None of the withheld responses contained a ratio or numerical payload. Every admitted ratio matched the lexical publisher multiplier. All grants were reachable by complete source identifier. No E-009 or E-010 module loaded in that process. Local file `pairs.json`, SHA-256 `40d739987db92621635e66ed095c76c5df6eae208d855852a1d275136b7553f0`.

### E-011 evidence and limits

**Bronze.** [Source catalog](../experiments/knowledge/science/pins.json) · [UO review controls](../experiments/knowledge/uo-review.json) · [core pins](../experiments/e007/manifest.json). The latest lock references ten objects totaling 20,427,870 bytes including the archive and its selected member. The registry retains two earlier UO bases, bringing the historical union to twelve objects and 21,723,040 bytes. The [operator profile](KNOWLEDGE-OPERATIONS.md#scientific-replay) identifies authority, rights and recovery limits.

| Publisher scope in the latest view | Acquired bytes | RDF graph triples |
| --- | ---: | ---: |
| QUDT v3.5.5, complete OWL graph within the pinned distribution | 6,982,142 | 134,411 |
| Imported SKOS and VAEM | 90,421 | 816 |
| UO v2026-10-12, complete OWL release | 647,954 | 7,354 |
| UO v2026-10-12, separate base projection | 647,751 | 7,352 |
| BIPM base-unit and SI prefix pages | 462,924 | 6 scoped base rows and 24 decimal rows |
| QUDT release archive | 11,433,808 | Container only |
| Retained BFO and RO core files | 162,870 | [E-007](E-007.md#e-007-initial-scientific-ingestion) |

**Compilation.** The five added RDF inputs contained 149,933 graph triples. Source-specific ledgers retained 120,077 named statements and deferred 29,856 triples involving blank nodes to their pinned graphs. No selected triple was unaccounted for. Projecting across source views yielded 6,572 distinct named subjects and 7,167 scoped descriptions, including two deprecated descriptions. Roles overlap. The normalized vocabulary contains 2,945 units, 1,247 quantity kinds, 249 vectors and 33 prefix resources. A reported multiplier is a candidate even when the operation is outside scope.

| Current unit disposition | Count | Interpretation |
| --- | ---: | --- |
| Eligible | 55 | 12 mass, 12 electric current, 10 length, 10 time, 8 amount of substance and 3 luminous intensity. Counts include identities. |
| Deferred | 2,886 | 2,183 unsupported expressions outside the selected profile, 592 other out-of-scope rows, 99 missing permitted decimal paths and 12 offset or expression cases inside the selected kinds. |
| Unknown | 4 | Missing unambiguous symbols in the selected profile. |
| Conflicting or quarantined | 0 | One conflicted publisher mapping in January. Historical evidence remains accessible locally. |

All 2,945 units have a published multiplier and a recorded disposition. The two expression groups total 2,195 and include conservative exclusions. Counts use the first applicable reason per unit in this release. General OWL expressions and other scientific predicates keep their source records. No offset, logarithmic, compound, synthetic or cross-kind operation qualified.

**Revision.** January’s prefix literal yielded 100 against the SI hundredth. July changed the external definition. Both role-separated six-class matrices retained ten warranted and 26 unknown pairs. The two paths under UO:0000015 reach UO:0000298. The dependency walk from the two artifact hashes reached four IDs including the roots. Only the length-scoped centimetre judgment changed from conflict to eligible. The other 2,944 judgment IDs were stable. Rebuilding the whole lock rechecked them. October retained the corrected scale despite the separate centiMorgan edit. Changed evidence and a changed manifest each require a new proof.

The [revision controls](../experiments/knowledge/science/revision.py) ran 29 predeclared requests at each of three views. All 31 licensed values matched and 56 refusals had no number. Examples include 1,000,000 µm → 1 m, 1/3 m → 1,000,000/3 µm, 1 mg → 1/1,000,000 kg and 1 ms → 1/1,000 s. The engine withheld metres to seconds, temperature offsets, unsupported kinds, ambiguous requests and fixture identifiers. The fresh reader used the persisted scopes. It did not consult the control answers. The BFO and RO views still produced 25 and 121 warrants independently.

**Costs and identity.** Three full builds took 2.6543, 2.7196 and 2.7930 seconds in release order. Process peak RSS was 467,255,296 bytes including lifecycle work. The final scientific object was 7,497,913 bytes. Its named ledgers, core Silver and dependency graph bring the distinct compiled payload to 22,564,229 bytes. All isolated object files across history totaled 63,821,884 bytes excluding SQLite, scratch files and report copies.

- Active manifest `3023746f4a3c20dab72d3baeb671d08ede3ce3cb3ca474b0ee918708d8b19d4f`. Core stream `fa5ef16f58cdc0317c0effc15d4623fa3a1703f0e0e765ac0158460728ae7462`. Scientific object `38031e20ea6a7500cda7f7bb6cc715ecac11a5ae7d3ec196d3cbeaabbbb7ac46`.
- [Publisher lock](../experiments/knowledge/science/pins.json) SHA-256 `f71793413977bb607b9a1e4661fe2fc4f722129f51ad6479c96bb8d34ea824a1`. Each release also names its selected UO projection, two independent core originals, code profile and [policy](../experiments/knowledge/science/policy.json).
- Passed 38 kernel and console checks at validation and 53 pipeline, semantics, inspector, operations and unit checks. After [extracting rational arithmetic](../src/quantities.py) and [restriction tracing](../src/restrictions.py), 162 E-010 probes retained the prior dispositions and outputs. Its evaluator identity intentionally changed. The new local control logs `.e007/e011/e010-control.json` and `.e007/e011/e010-seed91.json` were identical.

**Interpretation.** [D-009](DECISIONS.md#d-009--accumulate-verified-scientific-silver) now has evidence for offline, reversible scientific reuse within the scoped SI scaling profile. The original SI tables establish reference and prefix semantics. The QUDT multiplier cross-check shares SI ancestry. The publisher projection limits the external literal review to one pinned correspondence. The compiler handles named RDF statements and a small selected restriction language. General definitions, equivalence, lack of an SI symbol and unseen syntax remain under [Q-015](OPEN-QUESTIONS.md#q-015--ontology-boundaries). This local trial exercised full rebuilds, without a production deployment, new kernel rules or general scientific publication.

### E-011 binding and final registry

**Reason for the repeat, 2027-01-01 UTC.** The [seed check](#e-011-offline-release-check) passed, then import cleanup in the revision driver alone changed its code digest. A fresh reader refused the previously matched profile. The earlier evidence remains historical. Restrict the profile to named mapping, storage and consumer inputs, including the interpretation tables. Keep the same scope, seeds, hardware, offline pins, comparison controls and five-event sequence. Require the same accepted identities, scales, source counts and dispositions as event 5 in the prior registry. Expect new object identities because the method is versioned. Check fresh replay, controller isolation and full scope on the replacement registry. Stop on any mismatch.

**Verified.** [Revision procedure](../experiments/knowledge/science/revision.py) built the final registry at `.e007/e011/verified`. Event 5 identifies manifest `088e55877a3dcecfee4ccca7f2bd3b2e16b43c0e056dc604b1a35ebca5ff3b74`. Its scientific object is `d8a84e6bd2e51e004bc5f67843e990c01a9393e2f74a48adda8b5b640175e38d`. The separate two-core stream remains `fa5ef16f58cdc0317c0effc15d4623fa3a1703f0e0e765ac0158460728ae7462`. A new offline process with seed 91 reproduced the exact manifest from the frozen sources. The historical and final methods have different profiles. Their scientific statements, scoped judgments, reasons, roots, original predicates, data tables and eligibility decisions compared equal. All five event transitions and three historical validation gates passed.

[Acquisition and eligibility](#e-011-evidence-and-limits) were identical. The packaged refusal control found the same 55 accepted and 17,615 withheld requests with zero mismatches. Comparing the ordered pairs across registries excluded the intended manifest difference. The final registry's `metrics.json` and `pairs.json` preserve the local measurements and queries. The new manifest is the [resume point](STATUS.md#next-action).

| Final build observation | Measurement |
| --- | ---: |
| January, July and October compilation within the full builder | 2.6543 s, 2.6372 s, 2.7930 s |
| Lifecycle process high-water memory, macOS bytes | 467,255,296 |
| Active scientific object | 7,497,691 bytes |
| Distinct active compiled payload, same boundary as above | 22,564,007 bytes |
| Historical registry object bytes | 63,820,552 bytes |

The conversion profile and ledger directly support fresh SI decisions. The system still needs reviewed correspondence and syntax rules for genuinely new representations. Persisted records should drive that investigation before the next acquisition.

## E-012 measurements, precision and uncertainty

### E-012 initial contract

**Pre-run plan, 2027-01-01 UTC.** M-03. Test whether a reusable metrology interpretation supports exact changes of representation, scoped comparison and reversible evidence review while preventing extra certainty from arithmetic. Use E-011 event 5 offline with the E-007 Python dependencies and a separate local registry for metrology. Replicate E-010 to check shared arithmetic and E-011 consumption to detect baseline drift. Inspect the kernel’s finite support and audit contracts before binding. Keep fictional observations, expected results and checks outside the compiler.

**Scope.** Pin BIPM, JCGM VIM, GUM and the locked QUDT records. Distinguish definitions, scoped mappings, event, report and assertion. Withhold unsupported methods, statistical models, nonlinear and offset conversions. Require explicit complete inputs, sensitivities, context and covariance before propagating a standard uncertainty. Hold out signed current. Refuse unlicensed units.

**Independent controls fixed before evaluation.** A rod report of 12.30 cm with standard uncertainty 0.05 cm and resolution 0.01 cm gives 123/1000 m, 1/2000 m and 1/10000 m respectively. An expanded uncertainty of 0.10 cm at k = 2 scales to 1/1000 m at unchanged k. [12.25, 12.35] cm maps to [49/400, 247/2000] m. Preserve lexical form. −250 mA gives −1/4 A. Negative physical extent or uncertainty, reversed bounds, zero denominator, mismatched kind or invalidated permission must produce no number. For uncertainties 3 and 4 in common units, the difference variance is 25 with declared covariance 0 and 13 with covariance 6. Missing grounds withhold combined uncertainty.

Exercise statistical overlap without equality, separation without logical contradiction, disjoint guaranteed exclusions and tolerance limits. Check two origins, duplicates, dependence, missing conditions, times, precision and missing uncertainty. Revoke and restore calibration and event evidence. Switch the prefix dependency between January and July and require no stale output. Retain historical proof and distinguish resource interruption from absent support.

**Gate.** Require independent expected answers and exact arithmetic. Count all unexpected outputs, unjustified conclusions, false precision or accuracy, duplicate votes and stale reuse. Require zero in each category, identical offline replay at hash seeds 17 and 91 in separate processes, traceable grounds, unchanged parent objects and passing prior controls. Record empirical inputs separately from admitted scientific operations and synthetic fixtures. Document errors before any justified retry.

### E-012 integration probes

**Before rerunning the gate.** A direct import probe outside the registry run encountered the staging guard. Use the normal lifecycle. A prototype bound all three local references and both historical scopes. The private checks exposed explanation-key drift and a mismatched lower endpoint in the initial test generator. Set the left interval to [12, 13] against [12, 15], giving [−3, 1] under subtraction as required by the frozen expectation. Keep the original answers fixed. The offline gate below used the corrected input.

### E-012 offline results

**Passed within the registered scope, 2027-01-01 UTC.** Following [D-010](DECISIONS.md#d-010--measurement-priority), compile an explicitly addressed extension of [E-011 event 5](#e-011-binding-and-final-registry). [Replay instructions](../experiments/knowledge/metrology/README.md) · [Interpretation](FOUNDATIONAL-WORLD-MODEL.md#measurement-interpretation) · [Independent expectations](../experiments/e012/expectations.json) · [Checks](../experiments/e012/controls.py)

| Layer | Observed scope |
| --- | --- |
| Bronze | Three complete local publisher PDFs, verified by [size and SHA-256](../experiments/knowledge/metrology/pins.json). Reused the parent’s BIPM tables and QUDT 3.5.5 evidence. |
| Silver | 41 located interpretations (30 VIM, 10 GUM, one amendment), 27 scoped relations and 10 QUDT schema correspondences checked against the stored ledger. Nine correspondences for context, one deferred. |
| Eligible | Four local rules for scaling, evidence, comparison and difference. Six parent base-kind scopes, with each conversion still subject to the original kind-specific grant. |
| Observations | [Two synthetic reports](../experiments/e012/reports.json) of two events plus private variants and copies. No empirical acquisition or foundational publication of reports. |

**Observed.** 85/85 dispositions matched. Twelve arithmetic or model results and eleven supported readings passed. All 62 other cases withheld a result number. Zero unexpected conclusions, invented precision or accuracy claims, duplicate independent votes, unauthorized numbers or stale answers in these controls. Exact examples include 12.30 cm → 123/1000 m with standard uncertainty 1/2000 m and resolution 1/10000 m. Signed current gave −1/4 A. For standard inputs 3 and 4, explicit covariances 0 and 6 gave difference variances 25 and 13. Declared hard enclosures yielded [−3, 1] for the difference. Separated statistical intervals stayed undecided. Disjoint guaranteed enclosures produced conflict.

**Revision.** Copies and shared chains failed the independence gate. Missing conditions and failed calibration withheld support. Auditing the certificate or report removed its current support, preserved history and left the other witness usable. Reinstatement recovered support. Interrupted evaluation remained incomplete. A changed catalog and a receipt used outside its parent were refused. Separate offline consumers of events 1, 2 and 5 returned unknown, 123/1000 m and 123/1000 m for the same centimetre report. The unaffected prefix remained usable under event 1. These are versioned reads with recomputation. No live switch of the verified parent was required.

**Reproduction.** The first corrected runs agreed. Readability cleanup and binding the request adapter changed the compiler fingerprint, so we rebuilt into clean local registries `.e007/e012/verified17` and `verified91` with hash seeds 17 and 91. Both produced Silver `04316e58447a6b0e01877a39349e74ef49839048e84bad0748431b838e01cb55` and byte-identical sorted answer and explanation logs (SHA-256 `b174986b504be2d4c69c997c5b8d20ef5ad71679e4d4bb6037765b9a337b6ff9`). A separate reader explained VIM 2.15 and evaluated caller data. The parent stayed at event 5. The 38 existing kernel and console checks and 53 pipeline, inspector, lifecycle and unit checks passed. E-010’s 162-query log and the full E-011 matrix (55 licensed, 17,615 withheld) each matched their prior file byte for byte. The E-011 audit retained 55 eligible, 2,886 deferred and four unknown units.

**Limits.** Declared lineage can hide coordination. A certificate, covariance or completeness statement is supplied testimony. These checks establish conditional behavior on synthetic inputs. Real instrument validation, empirical calibration, nonlinear propagation, automatic covariance estimation, population inference and publication remain open.

## E-013 optical flat calibration

### Prospective contract

Can the event 5 E-011 reader and its verified17 E-012 extension derive the standard uncertainty of NIST’s master surface contour from measured comparison scatter? E-012 used synthetic reports. This control introduces empirical aggregate data under the same release and [evidence requirements](OPEN-QUESTIONS.md#q-002--evidence-eligibility-and-acceptance).

**Source.** T. Doiron and J. Stoup, [Uncertainty and Dimensional Calibrations](https://www.nist.gov/publications/uncertainty-and-dimensional-calibrations), J. Res. NIST 102(6), 1997, [pp. 670–671, §10 and Table 11](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=820840). Both authors worked at NIST. Reuse the factual observations and mathematical relationships with attribution under the US federal work provision [17 USC 105](https://www.law.cornell.edu/uscode/text/17/105). No publisher files or third-party graphics redistributed.

**Inputs and independent target.** At position x on a fixed diameter, measure height relative to the endpoint line by helium-light fringe comparison with a Pulfrich viewer, controlled to ±0.1 °C, with prescribed supports. NIST calibrates master A against similar flats B and C using AB, AC and BC. Equations 13–16 give A = (AB + AC − BC)/2. Eight years comparing calibrations of one flat against two masters gave standard deviation 3.0 nm with 60 degrees of freedom. Use the authors’ assignment of that scatter to one comparison, without dividing again by sample size. Eq. 17 specifies equal marginal uncertainties and variance 3u²/4. Target the published 0.0026 µm at standard scale, nearest 0.1 nm. The explicit nm observation and Eq. 17 fix the scale where PDF extraction confuses micro and milli.

**Acceptance.** Test exact Length scaling and inspect the licensed difference operation. Require CC to derive the target from scatter without supplying the answer, manufacturing events or granting a new model. Check the reported propagation separately by exact squared rounding bounds. The three signed pairwise covariance contributions must cancel for Eq. 17 to apply. Shared flats, setup and references preclude inferring independence. Withhold unconditional support if covariance grounds, individual readings, instrument records or support locations are missing. Reject length to time and check that omitting correlation information leaves no authorized general propagation. The customer budget includes another 3.0 nm contribution and reports 0.008 µm at k=2. Use this only as context. A numerical match cannot validate the surface or calibration independently.

### E-013 execution

**Numerical agreement, CC derivation blocked.** Used the read-only verified parent at active event 5 and the exact validation run identified in the [reader scope](../experiments/inspector/README.md#reader-scope). With PYTHONPATH=.venv/lib and python3 -B, opened Workbench.select(None) as the existing read adapter. ScientificView.ask with Length, nm, m and lexical 3.0 returned 3/1000000000 m. Changing only the destination to s withheld conversion. The metrology license lookup for difference and verified catalog exposed only x−y with coefficients 1 and −1. The [model gate](../src/metrology/operations.py) requires explicit covariance and a complete budget. Missing covariance gives unknown. Inspection establishes that three inputs with coefficients ½, ½, −½ cannot pass this gate. No fabricated reports or difference dispatch were used. Scaling a supplied uncertainty would import the answer.

**Independent arithmetic control.** Python Fraction evaluated the displayed variance as 27/4 nm². The squared rounding boundaries are 2601/400 and 2809/400 nm². Strict containment proves the positive root rounds to 2.6 nm, exactly 0.0026 µm at publication precision. No approximate square root was required. This reproduces the paper’s arithmetic conditional on Eq. 17. The general variance adds (cov(AB,AC) − cov(AB,BC) − cov(AC,BC))/2. The article supplies no matrix or joint observations establishing cancellation. Sixty degrees of freedom alone cannot reconstruct the scatter. The result concerns the measured reproducibility series and its derived master uncertainty, with no individual customer contour or independent physical validation claimed.

**Controls.** PYTHONPATH=.venv/lib python3 -B -m unittest experiments.inspector.test_workbench.WorkbenchTests.test_history experiments.inspector.test_workbench.WorkbenchTests.test_synthetic experiments.inspector.test_workbench.WorkbenchTests.test_precision_and_refusal passed 3/3. Only Markdown changed. The read used the existing immutable objects and read-only histories. No release rebuild, receipt modification or publication.
