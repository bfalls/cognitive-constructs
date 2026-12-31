# Experiments

Experiment register for [Cognitive Constructs](../README.md). The five experiments are proposals; none has a documented execution, result, or conclusion. Read prior run records before planning work and preserve negative findings. See [architecture](ARCHITECTURE.md) and [open questions](OPEN-QUESTIONS.md).

## Register

| ID | Experiment | Status | Results and conclusions |
| --- | --- | --- | --- |
| E-001 | Minimal cognitive kernel | Proposed | Not run; none recorded. |
| E-002 | Discover an ordered dimension | Proposed | Not run; none recorded. |
| E-003 | Contradictory testimony | Proposed | Not run; none recorded. |
| E-004 | Concept composition and causal learning | Proposed | Not run; none recorded. |
| E-005 | LLM-assisted acquisition | Proposed | Not run; none recorded. |

## Initial proof-of-concept experiments

The first prototype should focus on one cognitive capability at a time rather than building a large knowledge base or a general-purpose chatbot.

### Experiment 1: Minimal cognitive kernel

Implement a small candidate set of operations and specify their input/output semantics, preconditions, postconditions, and invariants. Test composition, reproducibility, and explanation traces. Investigate formal verification of a limited subset.

### Experiment 2: Discover an ordered dimension

Provide an initially unlabeled stream of scalar observations and opportunities to compare or change the observed state. Test whether the learner discovers ordering, changes, and meaningful groupings. Introduce human labels separately and evaluate whether they map to the discovered representations. Document what the interface already reveals about the underlying dimension.

### Experiment 3: Contradictory testimony

Establish a small set of experimentally supported beliefs. Introduce false claims, ambiguous claims, and legitimate counterexamples. Verify that the system does not silently overwrite established beliefs and that it can revise them when sufficiently strong evidence warrants it.

### Experiment 4: Concept composition and causal learning

In a simple simulated environment, expose the system to movement, contact, containment, and changes of state without explicitly providing the target rules. Evaluate whether the system can form reusable abstractions, predict novel situations, and distinguish correlation from causal effects using interventions. Avoid embedding the expected answers in the observation API.

### Experiment 5: LLM-assisted acquisition

Compare a learner receiving candidate assertions from an LLM with a learner receiving the same underlying evidence without that assistance. Measure whether the teacher speeds learning, whether erroneous assertions are caught, and whether the resulting reasoning system still operates after removing the LLM.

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

The truth-axioms discussion suggested two probes reporting different temperatures for the same ice sample. This is an unrun candidate scenario within E-003, not a completed experiment or a sixth adopted experiment.

Investigate whether the system can retain both reports, track their contexts, propose checks distinguishing a faulty probe from a real temperature difference, and revise only the beliefs affected by new evidence. Specify the available checks and the expected outcomes before running it. Use the result to evaluate the candidate principles in [Architecture#Foundational axioms — unresolved](AXIOMS.md#foundational-axioms--unresolved).
