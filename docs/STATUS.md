# Project status

Authoritative operational entry point. **Objective** — investigate whether explicit, grounded knowledge and deterministic cognitive operations can support learning and reasoning without a runtime LLM. [Vision](VISION.md) · [Accepted decisions](DECISIONS.md)

## Current state

**Active milestone M-03 · In progress.** Verify scientific knowledge compiled for the finite kernel under [D-005](DECISIONS.md#d-005--foundational-world-model-research). The local lifecycle tangent is closed. Scientific work resumed with E-009.

**Active task** — scope the proposed E-010 experiment on quantity representation, dimensional compatibility, measurement semantics and deterministic unit conversion. The [pipeline discussion](https://chatgpt.com/c/6b3725f5-031c-83e8-84ba-253b528c673d) proposed this follow-up. Design review, implementation and validation are pending.

## Next action

Draft a pre-run contract for review under [Q-015](OPEN-QUESTIONS.md#q-015--ontology-boundaries). Start with the [E-009 six-class view](EXPERIMENTS.md#e-009-first-local-run). Hold it fixed and trace both restrictions to the external **centi** definition (UO:0000298). Compare January and July against an independent exact prefix reference. Specify how a changed definition reopens review, how a measurement relates a value and unit to a quantity kind, and when incompatible dimensions or missing evidence must prevent arithmetic. Stop at the proposed contract pending authorization.

**Resume boundary.** All three slices excluded the corrected definition. Class paths survived across releases, and withdrawing the shared parent reduced warranted pairs from ten to four per view. Numerical conversion remains unlicensed. Keep the two-core baseline separate from these temporary views.

## Master roadmap

M-01 through M-08 follow the [development sequence](ARCHITECTURE.md#development-sequence). Completion applies only to the named trial. Pending work awaits prerequisites or authorization. Suspended work has a saved return point. Blocked work needs a dependency resolved. Deferred work awaits reprioritization.

| ID | Milestone | State and evidence |
| --- | --- | --- |
| M-01 | Maintain the finite reference kernel throughout | In progress. [E-001, E-003 and E-005](EXPERIMENTS.md#execution-records) completed within fixtures. [Concealed dependence](EXPERIMENTS.md#e-003-consensus-independence-test) remains a failure case. |
| M-02 | Scope the Foundational World Model | Completed for the [initial vocabulary and admission boundary](E-007.md#sources-and-admission-boundary). [Scientific mappings](FOUNDATIONAL-WORLD-MODEL.md) remain provisional. |
| M-03 | Acquire Bronze and verify Silver records | In progress. [E-007](E-007.md#e-007-initial-scientific-ingestion) completed bounded BFO and RO core builds and classification. [E-009](EXPERIMENTS.md#e-009-role-separated-units) completed role-separated Units Ontology classification. E-010 is the proposed next semantic check. |
| M-04 | Evaluate persistent Gold and bounded retrieval | Pending verified records and [reference equivalence](STORAGE-ARCHITECTURE.md#storage-boundary-and-equivalence). |
| M-05 | Integrate scientific reasoning | Pending [counterexample and revision checks](OPEN-QUESTIONS.md#q-012--scientific-compilation-and-reuse) including incomplete searches. |
| M-06 | Evaluate active acquisition and task reasoning | Pending [retention and plan verification](ACTIVE-KNOWLEDGE-ACQUISITION.md). |
| M-07 | Ground natural language interaction | Pending [task and explanation interfaces](ARCHITECTURE.md#development-sequence). |
| M-08 | Investigate autonomous software engineering | Pending independent evaluation and transfer. [E-006](OPEN-QUESTIONS.md#q-009--software-engineering-milestone-and-domain-independence) remains provisional. |

## Tangents and suspended tasks

**Active tangent** — none. **Suspended stack** — empty. Push interruptions newest first and restore the top task on completion using the [session procedure](../AGENTS.md#resume-and-maintain-execution-state).

| Completed tangent | Completion evidence and return point |
| --- | --- |
| Documentation librarian | [Navigation](../README.md#documentation), [run records](EXPERIMENTS.md#register) and [operator workflow](KNOWLEDGE-OPERATIONS.md#normal-operation) organized in commit `3b45c2a`. Returned to lifecycle implementation. |
| D-006 local lifecycle | [E-008](EXPERIMENTS.md#e-008-local-knowledge-lifecycle) met bounded local Silver replay, activation, rollback and recovery needs. The isolated trial restored both cores at event 3. [Fresh registries](KNOWLEDGE-OPERATIONS.md#activate-in-a-local-trial) start at event 0. Returned to M-03 with [E-009](../experiments/e009/README.md). |

## Blockers and deferred work

- **Blocked** — January UO redistribution awaits rights confirmation. Local comparison can proceed. Retry live RO discovery when GitHub quota permits. The [reviewed pins](KNOWLEDGE-OPERATIONS.md#normal-operation) support offline work.
- **Deferred** — retain the [late correction investigation](OPEN-QUESTIONS.md#q-002--evidence-eligibility-and-acceptance), obsolete declaration reversal control and snapshot cost measurements before scaling. Revisit [property alignment](E-007.md#occurs-in-review) before sharing mappings and [governance and recovery](OPEN-QUESTIONS.md#q-016--knowledge-operations) before broader publication.
- **Pending proposals** — [E-002 and E-004](EXPERIMENTS.md#register) remain unrun. The [one-year goal](VISION.md#rapid-bootstrapping-and-continuous-development) remains aspirational.

## Research boundaries

- **Foundations** — [A-000](AXIOMS.md#a-000--objective-reality-and-truth-seeking) accepted under D-004. Five candidate axioms are draft v0.1, unadopted and unvalidated; minimality and sufficiency are not established.
- **Architecture** — [D-003](DECISIONS.md#d-003--automated-learning-with-evidence-based-revision-protection) accepts automated inherited-knowledge acquisition, continuous learning, category-appropriate evaluation, revision protection, and epistemic integrity. Component design, development layers, observation interfaces, and “minimum innate cognition, maximum knowledge acquisition” remain provisional.

[Kernel and console](COGNITIVE-KERNEL.md#first-executable-slice) use Python for finite evaluation with supplied interpretations and externally authenticated principals. Production technology remains open.
