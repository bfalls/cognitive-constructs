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
| E-007 | [Foundational World Model](FOUNDATIONAL-WORLD-MODEL.md#e-007-initial-ingestion-and-evaluation) | Bounded run | [Two reproducible builds](#e-007-initial-scientific-ingestion), 121 scoped judgments. Further gates open. |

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

Before running an experiment, add a dated record under its stable ID covering:

- The hypothesis and a measurable success or failure criterion.
- Initial knowledge, built-in assumptions, environment, inputs, and configuration.
- Method, controls, held-out cases, and reproducibility information.
- Observations and results, kept separate from interpretations.
- Conclusions, limitations, negative findings, and follow-up questions.
- Links to resulting decisions and the evidence or local artifacts supporting the result.

Preserve each run and its conclusions when later runs change the interpretation. The [test suite](../tests/test_kernel.py) is the executable fixture record.

## Candidate extension to E-003 — Disagreeing probes

The truth-axioms discussion suggested two probes reporting different temperatures for the same ice sample. This is an unrun candidate scenario within E-003, not a completed experiment or a separate experiment.

Investigate whether the system can retain both reports, track their contexts, propose checks distinguishing a faulty probe from a real temperature difference, and revise only the beliefs affected by new evidence. Specify the available checks and the expected outcomes before running it. Use the result to evaluate the candidate principles in [Architecture#Foundational axioms — unresolved](AXIOMS.md#foundational-axioms--unresolved).

## Proposed follow-up evaluations

- **E-007.** See [initial scientific ingestion](#e-007-initial-scientific-ingestion) for the first bounded trial and [remaining gates](FOUNDATIONAL-WORLD-MODEL.md#e-007-initial-ingestion-and-evaluation) for extensions.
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

## E-007 initial scientific ingestion

### Pre-run contract

2026-12-31, local arm64, Python standard library plus pinned RDFLib. First bounded acquisition and compilation under D-005. Hypothesis: two pinned cores can replay to identical canonical records and expose all omissions while the unchanged finite evaluator reproduces reviewed subclass consequences. This phase ends at the in-memory bridge.

Freeze BFO release-2024-01-29 and RO v2026-09-04 core.owl per the acquisition manifest. Treat RO's embedded subset as a separate interpretation pending comparison. Inspect the complete named class and object property sets up to 120 combined IDs. Only BFO named subclass edges enter the reasoning trial. Freeze external controls before running: BFO 0000040 → 0000004 → 0000002 → 0000001, also 0000015 → 0000003 → 0000001. Expect the first two-hop and three-hop results with authorization, unknown in reverse and on unrelated or unsupported relations. Preserve the restriction on 0000040 separately. Inject shared IRIs, same labels, imports, unsupported expressions, a separate opposition and alternative grounds. Expect explicit conflict, loss of ungrounded descendants after withdrawal, intact independent support, and refusal of damaged or unpinned inputs.

Require two clean offline compilations, identical bytes and IDs, complete triple accounting, zero unsupported warranted conclusions and every warranted route traceable. Record SHA-256, release identities, graph counts, withheld constructs, compilation wall time, process peak RSS, rules, inspections and work. Limit each source to 2 MiB, each graph to 10,000 triples, each build to 60 seconds and 512 MiB observed peak RSS, kernel to 1,000,000 work units. Stop on divergence. Use the existing 38 tests as the unchanged regression control. Record failures before justified retries.

**Pilot and retry rationale.** The first ad hoc summary indexed a triple field on a release row and raised KeyError. Filtering by record kind fixed the inspection. The first automated run passed 3/5. The synthetic ontology IRI coincided with its alternative class. Header classification hid that declaration and the bridge rejected the missing predicate. Separate fixture identities, narrow header recognition and quarantine mixed roles. Retest with deliberate punning, whole-graph accounting, independent closure and two fresh offline builds. No change to the evaluator.

### Sources and admission boundary

Use the [replay instructions and rights notices](../experiments/e007/README.md) and [release lock](../experiments/e007/manifest.json) for exact URLs, SHA-256, ontology and version IRIs, attribution and licenses. Verified both tag resolutions against GitHub and compared the tagged files’ Git blob identities with the acquired bytes. The RDF/XML ontology, version and license fields agreed with the pins. Both declared empty import sets.

- [BFO release-2024-01-29](https://raw.githubusercontent.com/BFO-ontology/BFO-2020/044490fc5100ffed6df7d4d15cbc167698b6fdee/src/owl/bfo-core.owl), commit `044490fc5100ffed6df7d4d15cbc167698b6fdee`, 97,258 bytes. Acquired 2026-12-31T22:14:13+00:00 UTC (local cache creation time).
- [RO v2026-09-04](https://raw.githubusercontent.com/oborel/obo-relations/091f4761ec84657cc336d623e02006d6c351722c/core.owl), commit `091f4761ec84657cc336d623e02006d6c351722c`, 65,612 bytes. Acquired 2026-12-31T22:14:13+00:00 UTC (local cache creation time).

The [RO Core background](https://oborel.github.io/obo-relations/ro-core/) describes an embedded BFO subset. All twelve RO named subclass pairs also appear in BFO. Among 14 shared classes and three shared properties, eight outgoing structural signatures differ. The label for BFO_0000054 varies (“has realization” versus “realized in”). BFO_0000066 has inverse BFO_0000183 in BFO and BFO_0000067 in RO. RO also supplies domain and range there. Distinct inverse names alone do not prove incompatibility because distinct IRIs need not denote different properties. These differences prevent automatic substitution. No explicit contradiction was detected among the admitted named edges. No full logical consistency check was performed.

RO’s BFO_0000050 part-of carries a transitivity declaration and RO_0001900 context metadata pointing at RO_0001901. BFO distinguishes continuant parthood (BFO_0000176). A role may inhere over its own lifetime without being realized throughout. Preserve the original restrictions and temporal annotations. A binary property cannot be presumed to license a timeless rule. BFO’s named taxonomy alone supplied the primary evaluation view. RO served as a separate direct view and overlap control.

### Observations

Both clean offline processes (Python 3.15.2, RDFLib 7.2.1, macOS arm64, hash seeds 17 and 91) emitted **655034 bytes**, byte-for-byte identical including stable IDs. Silver SHA-256 was `fa5ef16f58cdc0317c0effc15d4623fa3a1703f0e0e765ac0158460728ae7462`. Compilation through serialization and hashing took 0.1619 and 0.1621 s. Total measured build and bridge wall times were 0.1704 and 0.1708 s, with process peaks of 48.17 and 48.00 MiB. These local timings exclude online transfer, package install and interpreter startup. Memory includes imports and the reference snapshot.

| Release | Graph triples | Supported | Metadata | Deferred | Quarantined | Classes | Object properties | Named subclass edges |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BFO | 1,015 | 122 | 252 | 641 | 0 | 36 | 40 | 35 |
| RO | 519 | 69 | 129 | 321 | 0 | 14 | 30 | 12 |

Of 1,534 triples, 191 were supported, 381 metadata and 962 deferred. Each graph triple has one release-local evidence or preservation row. The 1,588 rows also include two releases, 35 distinct assertion records and 17 comparisons. There are 36 distinct named classes and 67 object properties, 103 combined identifiers. Both restored release graphs were isomorphic to their publisher inputs. No declared named individuals occurred. Instance mapping and quarantine were tested synthetically. The inputs include 120 label triples, nine SKOS alternate labels, 33 IAO alternative terms and 31 plus two restrictions. Declarations are distinct from property entailments. Unsupported structures remain inspectable and cannot serve as facts in this trial.

**Reference evaluation.** Direct BFO admission produced 35 warrants. With transitivity enabled, 35 reports and 174 ground rules produced 121 warranted signed atoms (86 added), 1,392 rule inspections and 1,636 budget units. Grounded witness coverage was 121/121. A separate traversal of the original named-vertex taxonomy agreed with the complete support and warrant sets. Zero extra or missing conclusions under that oracle. Material entity reached entity through independent continuant and continuant. The reverse and process under continuant were unknown. Withdrawal removed dependent support, preserved the earlier answer and left the unrelated process branch intact. The synthetic diamond retained another justification after withdrawal. Injected explicit opposition produced conflict, then correction restored acceptance.

**Controls.** After fixing the pilot, six checks passed. Adding negative acquisition, release boundary, profile and isomorphic reconstruction controls brought the final [ingestion suite](../experiments/e007/test_pipeline.py) to 11/11 in 0.685 s. All 38 pre-existing tests passed in 2.570 s. The output comparison used two new directories with the same verified Bronze cache. No kernel or prior regression changes were needed.

### Interpretation and remaining limits

The results support repeatable projection of the named fragment under fixed inputs and a tested parser. Source edges are publisher assertions. A class definition constrains interpretation. Neither constitutes an independent empirical measurement. The 86 additional conclusions follow conditionally from the supplied graph and authorized rule. This trial supplies no objective truth labels or evidence that an entire ontology is consistent. A graph-level accounting test cannot establish full OWL meaning. The pilot identity collision demonstrates the risk of normalizing a resource before considering its roles.

The finite adapter grounds joins for possible reachable pairs before the first pass. This can approach cubic rule volume. Canonical blank-node comparison, full graph materialization, complete recomputation and copied explanation snapshots have separate costs. The work budget does not meter parsing, grounding or memory. The limits above are stop criteria for this trial. Timing and RSS are observations rather than enforced process isolation. Stable replay here does not establish cross-parser byte equivalence. No Gold performance experiment, full science transfer, measurement conversion, real-world counterexample or next scale gate was attempted.

## E-007 source comparison and inspection

### Pre-run plan

2026-12-31, local arm64. Reuse the first trial's identical Bronze pair to test a new inspection boundary and regression equivalence. No ingestion scale gate or Gold run. Check both directions of 0066, inverse typing, chain order, annotations and neighboring axioms in separate release graphs. Expect no automatic mapping. Require justified structural match, equivalence, conditional, incompatible and unresolved controls. Compare separately evaluated named-class routes with the reference and expose exclusions. Screen one additional module before authorizing any admission.

Build disposable indexes from fixed synthetic stars of 1,000, 10,000 and 100,000 edges. Use one fresh headless Chromium page per size. Measure build, first view and repeated indexed lookup and expansion, heap and resident memory before and after 100 navigations. Require exact limits, explicit truncation, bounded client lists and no inferred edges from navigation. Hypothesis: tenfold increases in the index will not double retained JS heap with a fixed view. Compare observed renderer and backend costs separately. Stop on incomplete inputs, 512 MiB backend RSS or 120 s per scale. Retain prior 38 regressions and 11 E-007 checks.

Pilot: the index exposed 35 direct and 86 derived BFO links and 12 direct and 13 derived RO links in independent views. The first browser driver timed out on a horizontal SVG line despite two derived edges in the DOM. Playwright visibility requires a nonempty bounding box. Check attachment for lines and visibility for interactive nodes. Repeat the real-source smoke check before the planned stars.

Replication control: repeat the same browser workload after making the scientific file handle explicit (the first API run reported an unclosed Silver stream), adding class review flags and exposing evaluation tick. Check root page advance and rapid navigation cancellation. Compare the largest star with a second, tighter 5-node/4-edge/3-record view to isolate view size. No increase in repository scale.

### Semantic observations

The [review](FOUNDATIONAL-WORLD-MODEL.md#occurs-in-review) classified BFO_0000066 as unresolved. The local formal partition contained 16 BFO and 14 RO triples. 0000054 and 0000055 matched structurally with different notes. The two inverse identifiers each lacked its counterpart declaration in the other core. The ordered-chain, incoming-inverse, union, swapped-axiom, domain-overlap and disjoint-witness controls tested the limited review mechanism. None granted authority. Both modules remained separately evaluated. No object-property reasoning was enabled.

The [scientific projection](../experiments/inspector/README.md) built locally in 0.053 s, 3,063,808 bytes. It read actual Silver records, re-evaluated each view independently at trial revision 1 and indexed the direct and derived counts above. The headless browser opened both property columns, located the unresolved warning, inspected a material-entity kernel route, zoomed, selected a neighbor and switched releases without page errors. The panel controls exercised pagination, bounds, deferred material and synthetic quarantine. Neither real release contained a quarantined record.

### Local workload observations

[Driver](../experiments/inspector/measure.cjs), Chromium headless shell 159.0.8154.6, Node 22.19.0, Playwright Core 1.56.1, local arm64. Per size start a new service and browser. Measure readiness from spawn to bound address, then browser launch through first search result. Use a root with N children, a common label prefix, one synthetic evidence card per child, no reasoning and a single browser. Build time is separate. The synthetic star is deliberately high degree. No server process approached the stop bounds in the samples.

| Star edges | Index seconds / bytes | Server ready / browser to first hit ms | Prefix search p50 / p95 / p99 ms | Navigation p50 / p95 / p99 ms |
| ---: | ---: | ---: | ---: | ---: |
| 1,000 | 0.009 / 352,256 | 60 / 237 | 0.6 / 1.0 / 1.3 | 2.1 / 2.8 / 3.5 |
| 10,000 | 0.183 / 3,203,072 | 50 / 165 | 0.7 / 1.1 / 1.6 | 2.1 / 2.7 / 3.5 |
| 100,000 | 0.622 / 31,657,984 | 48 / 110 | 0.7 / 0.9 / 1.4 | 2.1 / 2.4 / 2.9 |
| 100,000, tighter limits | same file | 44 / 129 | 0.6 / 0.9 / 1.0 | 2.1 / 2.5 / 3.3 |

For each row repeat 100 prefix searches and 100 selections alternating leaf and hub. Time from browser dispatch through response handling and DOM updates. Navigation includes the graph and the selected panel. It includes polling delay and excludes any guarantee of completed display painting. The driver collected JS garbage before the initial and final measurements. Renderer RSS sums renderer processes reported by Chromium. Server RSS uses the Python reader PID. All memory columns are before → after in MiB.

| Edges and limits | Live JS heap | Renderer RSS | Backend RSS |
| --- | ---: | ---: | ---: |
| 1,000 | 1.93 → 1.98 | 117.70 → 129.75 | 28.31 → 28.52 |
| 10,000 | 1.93 → 1.98 | 117.56 → 129.44 | 28.34 → 28.59 |
| 100,000 | 1.93 → 1.98 | 117.72 → 130.00 | 28.39 → 28.56 |
| 100,000 tight | 1.86 → 1.93 | 117.44 → 126.53 | 28.30 → 28.47 |

The initial real-release smoke replay passed. The first extended automation attempt timed out waiting for a synthetic line. Explicitly seed the root search and wait for current requests to drain before checking the active graph. The corrected driver confirmed truncation, different successive adjacency pages, search paging and the final leaf after a burst of obsolete root requests. The normal window allowed 15 nodes, 14 edges and 12 items per list. The tighter one allowed 5, 4 and 3. API controls also rejected excessive depth and invalid filters and exhausted all 31 synthetic neighbors with no duplicates. The client replaces current windows on navigation. No hidden records were interpreted as absent evidence.

**Final checks.** 38/38 unchanged kernel and console controls, 11/11 original ingestion checks, 5/5 semantic tests and 4/4 inspector tests passed. A fresh scientific projection replayed successfully in the browser after adding metadata guards. JavaScript syntax checks passed. No change to the evaluator, original compiler or admission policy.

### Interpretation and limits

The retained JS heap satisfied the predeclared doubling check through a hundredfold change in index size. The tighter window slightly reduced retained heap and renderer RSS. Renderer RSS rose about 12 MiB over a default session even after JS collection. These single-machine samples support bounded display behavior for this workload. They cannot distinguish all caches from leaks or show indefinite stability. They omit peak renderer use, browser supervisor, GPU, shared OS pages, scientific build peak, cold disk eviction, multi-client load, long literals and production cardinalities. Search and navigation exercise inspection paths only. No billion-assertion or Gold result follows. The [storage evaluation](STORAGE-ARCHITECTURE.md#proposed-evaluation) remains separate.

### E-007 inspector layout replay

Repeated the [inspection workload](#e-007-source-comparison-and-inspection) to check the additional SVG elements, text measurement and layout work. Reused the validated BFO and RO projection and the three existing star indexes. The [driver](../experiments/inspector/measure.cjs) ran Chromium 159.0.8154.6 with the same 100 searches and 100 alternating selections per row. Times below are milliseconds. Memory is MiB before → after collection at each endpoint.

| Edges | Ready / first result | Search p50/95/99 | Expand p50/95/99 | JS heap | Renderer RSS | Reader RSS |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,000 | 62 / 253 | 0.7 / 1.0 / 1.3 | 2.4 / 3.3 / 5.8 | 2.02 → 2.10 | 130.66 → 151.17 | 28.58 → 28.80 |
| 10,000 | 62 / 121 | 0.7 / 0.8 / 0.9 | 2.4 / 2.9 / 3.8 | 2.02 → 2.10 | 130.58 → 151.30 | 28.64 → 28.86 |
| 100,000 | 44 / 121 | 0.7 / 1.0 / 1.4 | 2.4 / 3.2 / 3.5 | 2.02 → 2.10 | 130.69 → 150.88 | 28.59 → 28.88 |
| 100,000 tight | 44 / 118 | 0.6 / 0.9 / 1.1 | 2.2 / 2.7 / 3.1 | 1.97 → 2.09 | 129.36 → 145.69 | 28.53 → 28.69 |

Retained heap stayed below the doubling threshold. Default renderer growth increased from roughly 12 to 20–21 MiB per session. At 100,000 edges median expansion increased from 2.1 to 2.4 ms. These single runs measure radial navigation on synthetic stars. They exclude proof latency, sustained memory growth and peak costs. Paging, truncation, burst cancellation and DOM bounds passed.

The [scientific replay and captures](../experiments/inspector/README.md#layouts-and-recorded-support) used separate release views. BFO_0000040 reached entity through two recorded transitivity alternatives sharing three imported assertions. The two-hop window left one assertion unexpanded. Three hops showed six claims and four rules joined by twelve links. BFO_0000066 remained unresolved with separate release records and no displayed subclass link. The browser also checked RO navigation, relationship visibility, a synthetic shared child, a cycle and long labels. The pinned inputs supplied no positive conflict fixture. 38 kernel and console, 11 ingestion, 5 semantic and 7 inspector checks passed (61 total, including all 58 earlier controls).

### E-007 inspector memory diagnosis

The [layout replay](#e-007-inspector-layout-replay) measured a cold-to-warm increase. Repeat the 100,000-edge case across ten consecutive batches in one tab to distinguish redraw churn from accumulating live state. Keep the same hub and leaf workload and forced collection. Compare equal end windows at 100 and 1,000 selections. Sample Chromium document, DOM node and JavaScript listener counts as well as retained heap and summed renderer RSS. Chromium 159.0.8154.6, existing indexes and the [browser driver](../experiments/inspector/measure.cjs) on the same host. Units are MiB.

| Run | Renderer start / 100 / 1,000 | Live heap 100 → 1,000 | Nodes 100 → 1,000 | Listeners 100 → 1,000 |
| --- | ---: | ---: | ---: | ---: |
| Original viewer | 132.88 / 158.81 / 178.63 | 2.10 → 2.15 | 578 → 578 | 91 → 91 |
| Reused shapes and delegated actions | 133.11 / 154.48 / 173.69 | 2.12 → 2.18 | 586 → 586 | 53 → 53 |

**Diagnostic controls.** With the original client, clearing the display instead of drawing SVG reduced the total RSS increase from 45.75 to 26.19. Replacing canvas text measurement with estimated widths still yielded 42.52. A temporary fixed-response fetch substitute with the same window sizes and repeated leaf data gave 132.73 → 148.63 → 153.92. Separately, a direct Chromium debugging-pipe driver alternated the same selections with and without network event capture. On the original page the last 900 selections added 21.47 with capture and 8.69 without. After refactoring they added 18.81 with capture and 9.47 without. These short control runs point to initial rendering costs and a contribution from network instrumentation. They do not establish the owner of every resident page. No evidence of accumulating graph objects or per-navigation listeners surfaced in the sampled counts.

**Other checks.** The 1,000- and 10,000-edge stars ended their first 100 selections at 2.12 MiB live JS each and 154.67 and 154.42 MiB renderer RSS respectively. Median expansion was 2.4 ms on both and 2.5 ms on the largest first batch. On the pinned BFO projection, 1,000 alternating hierarchy and justification renders of BFO_0000040 ended each even selection at four rule instances. From batch 1 to 10 the renderer rose 213.38 → 225.20, heap 2.21 → 2.25 and listener count stayed at 53. DOM counts fluctuated between 894 and 900, ending at 894. The real run used a larger viewport and comparison panels. Its absolute RSS is not directly comparable with the stars.

The measured improvement is concentrated in warm-up and listener count. Browser RSS still grew after collection. These finite sessions cannot establish an indefinite ceiling or rule out native leaks. Compare steady windows at fixed viewport and instrumentation before attributing further changes to the client. All 61 Python checks and browser navigation controls passed. The four saved reference views matched byte for byte on replay.

## Candidate units module

**Exploratory screen only.** Prefer the [Units Ontology](https://obofoundry.org/ontology/uo.html) [base file](https://github.com/bio-ontology-research-group/unit-ontology/blob/311f3d222444fcf8adf032dfa58f3c1b55bd22af/uo-base.owl) over an immediate broad chemical import. The project is independently maintained and exercises a scientific distinction the existing adapter cannot safely flatten. No new Bronze pin or scientific admission was made.

For the [v2026-10-12 release](https://github.com/bio-ontology-research-group/unit-ontology/releases/tag/v2026-10-12), a separate read-only RDFLib screen of 647,751 bytes (SHA-256 `eabe138c8228962e2160f7c1735cb9a3fc21e0bf257f378c4709d1d6864d107b`) found 7,352 triples, no explicit OWL imports and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit the Units Ontology authors and contributors, retain the release, attribution and license links and disclose extraction changes on redistribution. The base ontology IRI ends in /uo/uo-base.owl and the version IRI ends in /uo/releases/2026-10-12/uo-base.owl. Pin and check dependencies anew for any future trial. The screening bytes were read in memory only.

**Observed.** 574 named classes, 275 also declared individuals, 592 named-class subclass pairs and 160 restrictions. No direct BFO, RO or PATO IRI dependency surfaced in the scanned terms. UO_0000008 (metre) and UO_0000015 (centimetre) both point to UO_1000008 (metre based unit), which points to UO_0000001 (length unit) and then UO_0000000 (unit). The metre also points to UO_0000045 (base unit).

**Proposed follow-up, unrun.** Limit the initial module to those six named terms plus the anonymous structures and declared dependencies needed to inspect those edges. Pin the complete source externally and freeze a local extraction manifest with excluded references. Stop if the dependency boundary exceeds the current admission limit. Keep the full publisher graph out of the trial kernel. Compare current quarantine of mixed roles with an independently reviewed compiler view keyed by release, IRI and class versus individual role. Require a retained source correspondence for each role and no substitution of an individual for a class. Check forward length classification, failed reversal, wrong quantity kinds, a copied definition and withdrawal of the common parent. No type conversion from unit to physical object, quantity bearer or occurrence follows from labels. The absence of top-level imports leaves alignment open.

The current classification kernel can evaluate a qualified finite class projection with supplied grounds. Treat unit designators, measurement episodes and measured magnitudes separately. Keep numerical conversion unknown until an independent exact conversion definition, dimensional compatibility, uncertainty and arithmetic checks are licensed. A general typed quantity operation, contextual membership and richer restrictions would need distinct contracts and tests. Revisit ChEBI after these controls.
