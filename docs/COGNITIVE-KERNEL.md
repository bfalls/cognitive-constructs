# Cognitive kernel

Conceptual proposal, not an implementation or a finalized specification. The [axioms](AXIOMS.md) and [architecture](ARCHITECTURE.md) supply related draft constraints. No language, inference formalism, database, or verification technology is selected.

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

## Interface questions for the first prototype

The [architecture component table](ARCHITECTURE.md#candidate-architecture) describes responsibilities, not implemented APIs. Before implementation, specify observation and assertion formats, context and evidence references, kernel inputs and outputs, rule semantics, and the dependency information needed for revision. Keep learned concepts distinct from structure supplied by the environment or interface.

No programming language, database, inference formalism, or implementation technology has been selected. Start with a limited kernel and restricted interface. Use [Experiments](EXPERIMENTS.md) to test its behavior and [Decisions](DECISIONS.md) to record choices once accepted.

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

[D-003](DECISIONS.md#d-003--automated-learning-with-evidence-based-revision-protection) establishes requirements for automated learning, differentiated evaluation/protection, and knowledge integrity. The following operational contract requirements remain to be specified and tested; they do not select representations, schemas, or implementation technologies.

- Keep a reported assertion, admitted evidence, provisional acceptance, and a validated task result distinguishable. Evaluate under [EP-001–EP-005](AXIOMS.md#provisional-evidence-acceptance-policies), recording the applied policy and its assumptions so acceptance can be explained and reevaluated.
- Retain relevant category memberships, source and domain context, personal/conversation scope, protection assignment, independent and shared support, and [temporal conditions](#time-in-knowledge-representation). Missing classification or reliability is not permission to invent it.
- Check access authorization separately from evidence sufficiency. Route a proposed foundational change through explicit authorization; do not allow a conversation, definition edit, or source-policy update to bypass the relevant protection and evidence checks.
- On feedback or changed support, investigate the discrepancy and reevaluate only affected beliefs, rules, and transitive dependents, preserving valid historical claims and alternate justifications. Governed rules remain subject to their authorization requirements as well as evidence evaluation.
- Record significant changes with their cause, prior and resulting judgments, support, policy, scope, temporal applicability, and affected dependencies. Support auditable reversal rather than deleting history; reversal of a store change is not proof that the restored claim is true.
- Support both automated acquisition and deeper verification on demand. Learning from failures should retain reusable concepts and rules with scoped justification and held-out evaluation, not merely corrected outputs.

The canonical category and level descriptions are in [architecture](ARCHITECTURE.md#knowledge-protection-and-epistemic-integrity). Exact acceptance results, transition rules, authorization boundaries, and safe handling of incomplete evaluation remain open. Define testable contracts using the [E-001, E-003, and E-005 coverage](EXPERIMENTS.md#trust-and-continuous-learning-test-coverage) before implementing them.

## Next specification work

Review the draft axioms and specify a limited set of operations with preconditions, postconditions, invariants, evidence dependencies, and explanation behavior before implementing the [minimal-kernel experiment](EXPERIMENTS.md#experiment-1-minimal-cognitive-kernel). The unresolved scope and semantics remain in [open questions](OPEN-QUESTIONS.md).
