# Architecture

Working conceptual architecture; the components, values proposal, and learning mechanisms below remain proposals. See [axioms](AXIOMS.md) for truth, evidence, and revision commitments under review, and [cognitive kernel](COGNITIVE-KERNEL.md) for candidate primitives and specification work.

## Evidence, values, and action

This proposal distinguishes what the system has reason to believe, which values a judgment depends on, and what actions its governing policy permits. An evaluation can involve all three. For example, whether a surveillance policy reduced crime is an empirical question. Whether the reduction justified the loss of privacy also depends on how safety and privacy are weighed. The system should identify which parts of its assessment depend on evidence and which depend on stated values.

For contested questions about religion, free will, or political systems, the system should clarify the claim, evaluate the parts that admit evidence, and state the premises behind competing conclusions. It should leave the overall judgment open when the available evidence and arguments do not settle it.

If the system can act, candidate governing commitments include honesty, respect for consent, and avoiding unjustified harm. The proposal is to let new evidence revise beliefs and require explicit authorization to change core commitments. When an action involves uncertainty or competing commitments, the system should explain which facts and commitments govern its choice. See [Open Questions#Q-007 - Moral commitments and action under uncertainty](OPEN-QUESTIONS.md#q-007---moral-commitments-and-action-under-uncertainty).

## Working terminology

| Term | Working meaning |
| --- | --- |
| Axiom | An explicitly adopted foundational commitment; none has yet been selected. |
| Assumption | A provisional premise whose scope and dependencies should be recorded. |
| Hypothesis | A proposed explanation, rule, or relationship awaiting evaluation. |
| Observation | A recorded measurement or event, with context and provenance; it may be fallible. |
| Reported assertion | A claim from a teacher, document, or other source, retained separately from acceptance. |
| Accepted belief | A claim currently retained as supported, subject to revision. |
| Derived conclusion | A result obtained from named premises using specified rules. |
| Established finding | A documented experimental result within its tested conditions; no results are recorded yet. |
| Determinism | Reproducibility given identical inputs, knowledge state, configuration, and rules; it does not imply certainty. |

## Symbol grounding: What gives a relationship meaning?

A critical question raised during the discussion is how a relationship acquires meaning rather than simply being a label attached to a graph edge.

For example:

```text
Ice  --has-property--> Cold
Cold --opposite-of---> Hot
```

This represents information, but does not explain how the system understands cold, hot, or opposition. If every symbol is defined only by other symbols, the system may have no independent basis for interpreting them.

This is related to Stevan Harnad's symbol grounding problem: how symbolic representations acquire meaning grounded in something beyond arbitrary symbol manipulation.

### Example: Hot and cold

A system might observe a temperature sensor, changes in objects, and the effects of heating and cooling. It could learn an ordered dimension and associate linguistic labels with regions of that dimension in specific contexts.

```text
Sensor observations
    -> Ordered temperature dimension
        -> Relative temperature categories
            -> Learned concepts: hot and cold
                -> Contextual relationship: opposition
```

A relationship could have formal or executable semantics. For instance, greater-than can be defined through an ordering operation. Inside can be evaluated through a spatial containment model. Contradiction can be determined by whether propositions are mutually incompatible under matching conditions.

However, not all opposites are numerical, and hot and cold are context-dependent categories rather than exact logical negations. Learning that a relationship is meaningful and knowing when it applies are distinct problems.

The research challenge is to determine which semantics must be built into the system and which can be induced from experience. Grounding a symbol operationally does not establish that a machine has subjective understanding or consciousness.

## Contradiction detection and belief revision

Consider an adversarial or mistaken teacher asserting that ice is hot. A naive knowledge graph might accept the new assertion or overwrite the existing one.

A more robust system would separate observations, reported assertions, hypotheses, derived conclusions, and accepted beliefs. Each claim could retain its origin, relevant context, evidence, and dependencies.

Possible handling:

1. Record the new assertion without automatically accepting it as fact.
2. Resolve the intended meanings of ice and hot and identify the relevant conditions.
3. Compare the assertion against existing grounded observations and applicable rules.
4. Identify whether the claim conflicts with established beliefs under the same conditions.
5. Seek supporting evidence, alternative interpretations, or further measurements.
6. Accept, reject, qualify, or suspend judgment on the assertion based on evidence.
7. Reevaluate dependent conclusions if an established belief is revised.

The system should not reject every contradiction: established beliefs can be wrong. It should also avoid treating a statement as true merely because it is repeated, comes from an LLM, or is phrased confidently.

Jon Doyle's truth maintenance system is relevant prior research for maintaining dependencies and justifications and revising beliefs when assumptions change.

Key distinction:

- Logical correctness: whether a conclusion follows from the stated premises.
- Factual reliability: whether the premises are supported by trustworthy evidence.

Deterministic computation does not require certainty. An engine can reproducibly evaluate uncertain evidence, maintain competing hypotheses, and return an unknown or unresolved result.

## Using LLMs as teachers

An LLM could accelerate knowledge acquisition by proposing concepts, relationships, rules, explanations, and learning exercises or by extracting candidate assertions from source documents.

```text
LLM / Human / Documents / Environment
                 |
                 v
       Candidate assertions and concepts
                 |
                 v
       Evidence evaluation and validation
                 |
                 v
       Persistent knowledge and reasoning engine
```

The LLM is an optional external source of information. Its output should be treated as testimony or a proposed hypothesis, not as ground truth. Independent source verification and experimental evidence are preferred where feasible.

This separation permits two complementary research tracks:

- Developmental learning: start from minimal acquired knowledge and evaluate what can be discovered through experience alone.
- Bootstrapped learning: use existing knowledge sources and LLM-generated candidates to accelerate learning while preserving provenance and validation.

The long-term architecture should not require an LLM to perform inference or produce responses. Language understanding and generation are separate engineering challenges, and an initial prototype may use a restricted grammar or structured interface rather than attempt unrestricted natural language.

## Candidate architecture

```text
                External world and teachers
                          |
                          v
                  Observation interface
                          |
                          v
                  Learning / induction
                          |
                          v
              Concepts, assertions, evidence
                          |
                          v
               Verifiable cognitive kernel
                          |
                          v
               Inference, planning, revision
                          |
                          v
               Language interface / actions
                          |
                          v
                Feedback and experimentation
```

| Component | Responsibility |
| --- | --- |
| Cognitive kernel | Precisely defined operations and invariant checks. |
| Concept representation | Concepts, instances, relations, rules, contexts, and abstractions. |
| Memory and evidence | Observations, provenance, timestamps, hypotheses, and justifications. |
| Learning engine | Discover patterns, induce candidate rules, form concepts, and choose tests. |
| Reasoning engine | Perform deduction, evaluate alternatives, and support planning. |
| Belief revision | Detect incompatible claims, retain alternatives, and revise dependencies. |
| Environment | Provide observations, actions, simulations, and experimental feedback. |
| Language interface | Map language to semantic representations and semantic results back to language. |

No programming language, graph database, inference formalism, or implementation technology has been selected. A graph is a candidate representation, not necessarily a complete solution for every kind of knowledge.
