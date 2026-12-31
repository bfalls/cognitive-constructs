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

## Domain-independent mechanisms and acquired capabilities

**Status: Provisional proposal.** The kernel supplies general operations and checks; domain knowledge, linguistic mappings, programming rules, and reusable solutions should be represented as acquired content where feasible. The [four development layers](ARCHITECTURE.md#cognitive-development-and-knowledge-acquisition) do not establish which operations must be innate. Keep that boundary explicit so a supplied solver or hidden teacher cannot be mistaken for independent learning.

Observation adapters and domain tools supply inputs and measurable outcomes. A compiler, test runner, perception system, or teacher is not itself evidence that the kernel has acquired the concepts those tools already encode. Record their contribution and test what the kernel can explain, reuse, and revise independently. The [software-engineering experiment](EXPERIMENTS.md#e-006--software-engineering-as-a-learning-domain) is a candidate test of this boundary, not an approved implementation plan.

## Creativity as a capability to investigate

**Status: Hypothesis, not an established capability or an added primitive.** Investigate whether composition, analogy, abstraction, hypothetical reasoning, and evaluation can produce useful novel solutions. Generating combinations is insufficient: candidates must be assessed for relevance, originality relative to the learner's prior knowledge, feasibility, and performance on the stated task. Deterministic search does not by itself establish or exclude creativity.

Creativity may emerge from existing mechanisms, but the required representations, search strategy, and evaluation budget are unresolved. See [creative generalization questions](OPEN-QUESTIONS.md#q-010--creativity-and-long-term-capability) and the candidate extensions in [experiments](EXPERIMENTS.md#creativity-and-transfer-evaluation).

## Next specification work

Review the draft axioms and specify a limited set of operations with preconditions, postconditions, invariants, evidence dependencies, and explanation behavior before implementing the [minimal-kernel experiment](EXPERIMENTS.md#experiment-1-minimal-cognitive-kernel). The unresolved scope and semantics remain in [open questions](OPEN-QUESTIONS.md).
