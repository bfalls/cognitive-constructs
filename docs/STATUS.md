# Project status

Authoritative operational entry point. **Objective** — investigate whether explicit, grounded knowledge and deterministic cognitive operations can support learning and reasoning without a runtime LLM. [Vision](VISION.md) · [Accepted decisions](DECISIONS.md)

## Current state

**Active milestone M-03 · In progress.** Verify scientific knowledge compiled for the finite kernel under [D-005](DECISIONS.md#d-005--foundational-world-model-research). The local lifecycle tangent is closed. Scientific work resumed with E-009.

**Active task** — M-03 follow-up selection after [E-012](EXPERIMENTS.md#e-012-offline-results) passed its synthetic measurement scope under [D-010](DECISIONS.md#d-010--measurement-priority). E-011 remains the versioned conversion authority. The [Scientific Knowledge Workbench](../experiments/inspector/README.md#workbench-walkthrough) is available for private review. The published measurement remains to be selected.

## Next action

**Proposed follow-up.** Locate one openly reusable worked measurement with a documented measurand, conditions, calibration, dependency chain and independently published uncertainty calculation. Check the [evidence gaps](OPEN-QUESTIONS.md#q-002--evidence-eligibility-and-acceptance) before selecting it. Check the register and write the next contract before evaluating it. No new experiment assigned.

**Resume boundary.** Use E-011 event 5 at `.e007/e011/verified` and the [E-012 reader](../experiments/knowledge/metrology/README.md) at `.e007/e012/verified17`. Keep reports private. Minute and hour work remains [deferred](#blockers-and-deferred-work).

## Master roadmap

M-01 through M-08 follow the [development sequence](ARCHITECTURE.md#development-sequence). Completion applies only to the named trial. Pending work awaits prerequisites or authorization. Suspended work has a saved return point. Blocked work needs a dependency resolved. Deferred work awaits reprioritization.

| ID | Milestone | State and evidence |
| --- | --- | --- |
| M-01 | Maintain the finite reference kernel throughout | In progress. [E-001, E-003 and E-005](EXPERIMENTS.md#execution-records) completed within fixtures. [Concealed dependence](EXPERIMENTS.md#e-003-consensus-independence-test) remains a failure case. |
| M-02 | Scope the Foundational World Model | Completed for the [initial vocabulary and admission boundary](E-007.md#sources-and-admission-boundary). [Scientific mappings](FOUNDATIONAL-WORLD-MODEL.md) remain provisional. |
| M-03 | Acquire Bronze and verify Silver records | In progress. [E-007](E-007.md#e-007-initial-scientific-ingestion) completed bounded BFO and RO core builds and classification. [E-009](EXPERIMENTS.md#e-009-role-separated-units) completed role-separated Units Ontology classification. [E-010](EXPERIMENTS.md#e-010-first-local-run) completed automated review and exact conversion in the length fixture. [E-011](EXPERIMENTS.md#e-011-binding-and-final-registry) passed bounded persistence, revision and fresh-process reuse. [E-012](EXPERIMENTS.md#e-012-offline-results) passed bounded measurement and revision checks. |
| M-04 | Evaluate persistent Gold and bounded retrieval | Pending verified records and [reference equivalence](STORAGE-ARCHITECTURE.md#storage-boundary-and-equivalence). |
| M-05 | Integrate scientific reasoning | Pending [counterexample and revision checks](OPEN-QUESTIONS.md#q-012--scientific-compilation-and-reuse) including incomplete searches. |
| M-06 | Evaluate active acquisition and task reasoning | Pending [retention and plan verification](ACTIVE-KNOWLEDGE-ACQUISITION.md). |
| M-07 | Ground natural language interaction | Pending [task and explanation interfaces](ARCHITECTURE.md#development-sequence). |
| M-08 | Investigate autonomous software engineering | Pending independent evaluation and transfer. [E-006](OPEN-QUESTIONS.md#q-009--software-engineering-milestone-and-domain-independence) remains provisional. |

## Tangents and suspended tasks

**Active tangent** — none. **Suspended stack** — empty. Push interruptions newest first and restore the top task on completion using the [session procedure](../AGENTS.md#resume-and-maintain-execution-state).

| Completed tangent | Completion evidence and return point |
| --- | --- |
| Scientific Knowledge Workbench | The owner authorized this temporary extension after E-012 in the implementation request following *Knowledge Pipeline Review*. [Browser and reader checks](../experiments/inspector/README.md#workbench-checks) passed on the existing local releases. The workbench reads one event at a time and binds private reports to a verified parent and receipt. Restored M-03 follow-up selection at the original resume boundary. |
| Documentation librarian | [Navigation](../README.md#documentation), [run records](EXPERIMENTS.md#register) and [operator workflow](KNOWLEDGE-OPERATIONS.md#normal-operation) organized in commit `3b45c2a`. Returned to lifecycle implementation. |
| D-006 local lifecycle | [E-008](EXPERIMENTS.md#e-008-local-knowledge-lifecycle) met bounded local Silver replay, activation, rollback and recovery needs. The isolated trial restored both cores at event 3. [Fresh registries](KNOWLEDGE-OPERATIONS.md#activate-in-a-local-trial) start at event 0. Returned to M-03 with [E-009](../experiments/e009/README.md). |

## Blockers and deferred work

- **Deferred under [D-010](DECISIONS.md#d-010--measurement-priority)** — M-03 time extension. Resume when reprioritized. Inspect the deferred minute and hour records in [event 5](KNOWLEDGE-OPERATIONS.md#scientific-replay) against the BIPM SI Brochure table of non-SI units accepted for use with the SI. Determine whether the evidence licenses a reusable exact interval-to-reference rule. Include a refusal for unsupported calendar intervals. Check the register and record a prospective control under the next free ID before extending the compiler. This is a proposed scope.

- **Blocked** — January UO redistribution awaits rights confirmation. Local comparison can proceed. Retry live RO discovery when GitHub quota permits. The [reviewed pins](KNOWLEDGE-OPERATIONS.md#normal-operation) support offline work.
- **Deferred** — retain the [late correction investigation](OPEN-QUESTIONS.md#q-002--evidence-eligibility-and-acceptance), obsolete declaration reversal control and snapshot cost measurements before scaling. Revisit [property alignment](E-007.md#occurs-in-review) before sharing mappings and [governance and recovery](OPEN-QUESTIONS.md#q-016--knowledge-operations) before broader publication.
- **Pending proposals** — [E-002 and E-004](EXPERIMENTS.md#register) remain unrun. The [one-year goal](VISION.md#rapid-bootstrapping-and-continuous-development) remains aspirational.

## Research boundaries

- **Foundations** — [A-000](AXIOMS.md#a-000--objective-reality-and-truth-seeking) accepted under D-004. Five candidate axioms are draft v0.1, unadopted and unvalidated; minimality and sufficiency are not established.
- **Architecture** — [D-003](DECISIONS.md#d-003--automated-learning-with-evidence-based-revision-protection) accepts automated inherited-knowledge acquisition, continuous learning, category-appropriate evaluation, revision protection, and epistemic integrity. Component design, development layers, observation interfaces, and “minimum innate cognition, maximum knowledge acquisition” remain provisional.

[Kernel and console](COGNITIVE-KERNEL.md#first-executable-slice) use Python for finite evaluation with supplied interpretations and externally authenticated principals. Production technology remains open.
