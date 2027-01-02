# Architecture

Working conceptual architecture. [D-003](DECISIONS.md#d-003--automated-learning-with-evidence-based-revision-protection) accepts automated learning, differentiated evaluation and revision protection, and epistemic integrity as directions; component design, the values proposal, and detailed operational mechanisms remain provisional. See [axioms](AXIOMS.md) for truth, evidence, and revision commitments under review, and [cognitive kernel](COGNITIVE-KERNEL.md) for candidate primitives and specification work.

## Development sequence

[D-005](DECISIONS.md#d-005--foundational-world-model-research) establishes the next research priority. These are dependency milestones with no assigned delivery dates.

1. Maintain the tested kernel as the finite reference throughout.
2. Define the [Foundational World Model](FOUNDATIONAL-WORLD-MODEL.md) and choose a scoped scientific vocabulary and semantic boundary.
3. Implement Bronze acquisition and Silver compilation under [E-007](E-007.md#e-007-initial-ingestion-and-evaluation). Require pinned sources and traceable, replayable mappings.
   - Under [D-006](DECISIONS.md#d-006--knowledge-pipeline-lifecycle), extend the bounded builds with [release management](KNOWLEDGE-OPERATIONS.md).
4. Evaluate [persistent Gold storage and bounded retrieval](STORAGE-ARCHITECTURE.md) after verifying compiled records. Require semantic agreement with the reference.
5. Integrate and evaluate scientific reasoning against controlled counterexamples, including dependency changes and incomplete searches.
6. Develop [active acquisition and task reasoning](ACTIVE-KNOWLEDGE-ACQUISITION.md) on those evidence and revision contracts. Evaluate retention and plan verification before relying on them.
7. Develop natural language interaction grounded in explicit tasks, judgments and explanations. Structured inputs can support earlier tests.
8. Progress toward reliable autonomous software engineering with independent evaluation of changes, prerequisites and transfer. Earlier [E-006](EXPERIMENTS.md#e-006--software-engineering-as-a-learning-domain) trials can use restricted interfaces.

The kernel can call on a scoped working set supplied by its caller. The scientific baseline, acquired memory and personal views have separate admission and visibility rules. The proposed components above the kernel coordinate requests and checks. An optional teacher can supply instruction. Inference and task evaluation must operate without a runtime LLM.

The owner’s longer-term aim is collaborative maintenance of one shared body of knowledge. The [publication proposal](STORAGE-ARCHITECTURE.md#collaborative-revision-and-release) separates review and publication from distributed reasoning. The [task workspace](ACTIVE-KNOWLEDGE-ACQUISITION.md) retains its own scope.

## Truth seeking in the learning cycle

[Accepted A-000](AXIOMS.md#a-000--objective-reality-and-truth-seeking) governs acquisition, reasoning and communication. A proposed response to a failed prediction is to retain the prediction and observation separately, request a discriminating check, then trace corrections through dependent claims under D-003. Explain the evidence, scope and remaining uncertainty even under pressure to agree. A personal report can justify acknowledging an experience while leaving its physical cause open. The [Stage 3 reference](COGNITIVE-KERNEL.md#stage-3-minimal-cognitive-kernel-specification) evaluates supplied checks. Choosing and obtaining checks autonomously remains open.

## Evidence, values, and action

This proposal distinguishes what the system has reason to believe, which values a judgment depends on, and what actions its governing policy permits. An evaluation can involve all three. For example, whether a surveillance policy reduced crime is an empirical question. Whether the reduction justified the loss of privacy also depends on how safety and privacy are weighed. The system should identify which parts of its assessment depend on evidence and which depend on stated values.

For contested questions about religion, free will, or political systems, the system should clarify the claim, evaluate the parts that admit evidence, and state the premises behind competing conclusions. It should leave the overall judgment open when the available evidence and arguments do not settle it.

If the system can act, candidate governing commitments include honesty, respect for consent, and avoiding unjustified harm. The proposal is to let new evidence revise beliefs and require explicit authorization to change core commitments. When an action involves uncertainty or competing commitments, the system should explain which facts and commitments govern its choice. See [Open Questions#Q-007 - Moral commitments and action under uncertainty](OPEN-QUESTIONS.md#q-007---moral-commitments-and-action-under-uncertainty).

## Cognitive development and knowledge acquisition

**Status: Provisional proposal.** The organizing principle is **minimum innate cognition, maximum knowledge acquisition**: minimize built-in domain answers while enabling broad, evidence-evaluated learning. This does not mean minimizing necessary structure or accepting as much testimony as possible without validation.

| Development layer | Proposed role |
| --- | --- |
| Innate cognitive mechanisms | Domain-independent operations such as identification, comparison, inference, and composition; the candidate set remains in [cognitive kernel](COGNITIVE-KERNEL.md). |
| Foundational axioms | Explicit commitments governing claims, evidence, inference, and revision; the [five draft axioms](AXIOMS.md) remain unadopted. |
| Acquired knowledge | Knowledge obtained from instruction or experience, including inherited mathematics, language, scientific knowledge, and programming concepts. |
| Independently discovered knowledge | Candidate patterns, explanations, concepts, and solutions generated by the system and retained only with an appropriate justification. |

These are conceptual distinctions, not selected modules or a mandatory sequence. Discovered knowledge may become part of acquired memory, but its derivation must remain distinguishable from instruction and built-in structure. The first two layers supply a proposed starting framework, not a claim that all later capabilities follow automatically.

Three acquisition routes feed the same evidence-evaluation and belief-revision process:

- **Instruction:** Documents, datasets, databases, humans, and optional LLM teachers can transmit existing knowledge without requiring independent rediscovery.
- **Experience:** Sensors, simulations, and controlled experiments supply observations of events and interventions.
- **Independent reasoning:** Inference, composition, abstraction, and hypothesis formation generate candidate conclusions whose status depends on their premises and validation.

These routes can overlap: a dataset can contain another observer's measurements, and a document can report an experiment. Record the underlying origin and dependencies rather than treating the delivery channel as a guarantee of truth. See [knowledge origin and justification](AXIOMS.md#knowledge-origin-and-justification).

## Automated acquisition and continuous learning

**Accepted direction; operational cycle provisional.** [D-003](DECISIONS.md#d-003--automated-learning-with-evidence-based-revision-protection) permits automated bootstrapping from reference materials, structured datasets, technical documentation, human instruction, and optional LLM teachers through the acquisition routes above. No person must approve every fact. Initial source eligibility may be explicitly configured; this is a policy assumption, not proof that every statement from that source is true. All accepted claims must retain why they were accepted and remain challengeable and revisable.

Verify during acquisition when practical and investigate more deeply on demand or when contradictions, human feedback, or task failures expose a discrepancy. Deferring a costly check does not remove the requirement for a qualifying, disclosed justification. Continuous development begins with bootstrapping rather than being added only after it. A proposed cycle is:

1. Acquire information.
2. Interpret and contextualize it.
3. Evaluate evidence and applicability.
4. Provisionally accept, reject, or suspend judgment.
5. Apply knowledge through reasoning and practical tasks.
6. Observe results and receive feedback.
7. Investigate discrepancies.
8. Revise affected knowledge and reasoning rules when justified and authorized where required.
9. Retain validated discoveries for future use.

Human corrections are candidate evidence, not unconditional edits. In software tasks, investigate a reported failure, establish it through reasoning or execution, and learn the underlying concept or rule so the correction transfers to unfamiliar tasks instead of memorizing a patched solution. Evidence policies are drafted in [AXIOMS](AXIOMS.md#provisional-evidence-acceptance-policies); the [Stage 2 contracts](COGNITIVE-KERNEL.md#stage-2-representation-and-contracts) and [checks](EXPERIMENTS.md#stage-2-contract-checks) remain provisional.

## Knowledge categories

**Accepted direction; initial categories provisional.** Apply evaluation and revision policies appropriate to the kind of claim. Proposed categories overlap; they are not a mutually exclusive taxonomy or automatic truth, reliability, or protection assignments.

| Proposed category | Evaluation distinction |
| --- | --- |
| Formal truths and mathematical relationships | Evaluate under explicit premises, definitions, and inference rules. |
| Established empirical and scientific knowledge | Retain substantial evidence and its scope; permit rigorous challenges and genuine discoveries. |
| Provisional scientific knowledge and hypotheses | Preserve uncertainty, alternatives, and the evidence still needed. |
| Dynamic and time-dependent facts | Require applicable temporal support rather than assuming the last report is current. |
| Historical facts | Separate the event's time from later evidence and corrections. |
| Definitions and linguistic conventions | Preserve the semantic context and version of a convention. |
| Personal beliefs and opinions | Attribute the belief to its holder rather than accepting its content as shared fact. |
| Individual preferences | Scope testimony to the individual and applicable context and time. |

Keep empirical reality distinct from terminology, interpretations, conventions, beliefs, and preferences. Renaming a concept or changing a definition may change how a sentence is interpreted, but must not silently rewrite the underlying empirical observations or their original meanings. Changing an individual's preference is not a change in shared empirical truth. [Temporal representation](COGNITIVE-KERNEL.md#time-in-knowledge-representation) and [source handling](AXIOMS.md#provisional-evidence-acceptance-policies) remain separate dimensions of evaluation.

## Knowledge protection and epistemic integrity

**Accepted direction; L0–L3 are a provisional scheme.** Revision protection concerns authorization, scope, and the rigor of evidential challenge; it is not a numerical confidence scale. L3 is a scope boundary rather than a declaration that personal knowledge is less credible.

| Proposed level | Knowledge and revision treatment |
| --- | --- |
| L0 — Foundational commitments | Adopted axioms and governing policies require explicit authorized modification. The current five axiom drafts are not thereby adopted. |
| L1 — Strongly established knowledge | Substantial justification requires a rigorous evidential challenge; empirical knowledge remains revisable. |
| L2 — Ordinary acquired knowledge | Apply standard evidence evaluation and revision. |
| L3 — Personal and conversational knowledge | Scope to the relevant individual or conversation; do not silently modify shared knowledge. |

Authorization to edit a store is different from justification to accept an empirical claim. Developer preference cannot determine protection, and legitimate discoveries must remain capable of overturning established beliefs. Exact classification, promotion, demotion, conflict handling, and revision mechanisms require experimentation. Credible unresolved counterevidence can warrant suspended judgment while replacement remains under investigation.

**Engineering principle:** “The system should be resistant to persuasion, but responsive to evidence.” Repetition is not independent corroboration; popularity and authority alone do not establish empirical correctness. Track shared upstream sources, evaluate conversational corrections, and retain significant revision histories so changes can be explained and reversed with their affected dependencies. Prevent personal beliefs and terminology changes from bypassing the category and scope boundaries above. Protect foundational commitments from unauthorized modification while preserving legitimate authorized revision.

The objective is detectable and correctable bias, not a guarantee of bias-free source selection. Record origin, acceptance rationale, assumptions, competing evidence, demonstrated domain reliability, and why judgments changed. Signed knowledge baselines, versioned knowledge models, and append-only revision histories are candidate safeguards to investigate, not selected technologies or proof of factual correctness. An operator with unrestricted control over the software and its trusted baseline cannot be absolutely prevented from changing the system. Threat assumptions and recovery behavior remain [open](OPEN-QUESTIONS.md#q-011--revision-protection-and-knowledge-integrity).

## Technology-independent observation interfaces

**Status: Provisional proposal.** The kernel would consume explicit observation or assertion representations through adapters, without depending on a camera, biological sense, provider, or perception model. Supported source categories should include physical sensors, simulations, datasets, documents, human testimony, and external perception systems. An image detector or speech recognizer can propose interpreted observations; its outputs remain fallible inputs rather than accepted facts.

The interface should preserve source identity, the underlying evidence or its reference, observation and reporting times where relevant, units and scope, interpretation steps, reliability assumptions, and shared upstream dependencies. Where reliability is unknown, record that uncertainty. Separate an observation about a source or simulation from an assertion about the external world. Exact schemas, reliability measures, and adapter technologies are unresolved.

External perception may supply candidate descriptions, but should not silently perform the kernel's reasoning or become an undeclared runtime LLM dependency. Physical sensing can be added when a task needs it; learning useful concepts from reported observations and inherited knowledge need not wait for a human-like sensory training history. The [kernel boundary](COGNITIVE-KERNEL.md#domain-independent-mechanisms-and-acquired-capabilities) and [open questions](OPEN-QUESTIONS.md#q-008--development-layers-and-observation-boundaries) capture the remaining design work.

## Working terminology

| Term | Working meaning |
| --- | --- |
| Axiom | An explicitly adopted foundational commitment; A-000 is accepted. |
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

- Developmental learning: use a minimal acquired-knowledge baseline to evaluate what can be discovered through experience alone; this is a controlled research track rather than a requirement for every useful system.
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

The [first executable slice](COGNITIVE-KERNEL.md#first-executable-slice) uses standard-library Python and finite ground rules for bounded experiments. Production storage and verification remain open. A graph is a candidate representation, not necessarily a complete solution for every kind of knowledge.

## Computational paths

[Accepted milestone direction](DECISIONS.md#d-011--scientific-computational-relationships). M-03 establishes what each relationship permits, from which evidence and under which conditions. M-05 must evaluate whether the system can discover and compose such relationships at query time. The concrete future acceptance case is to convert **1 light-year to miles** by finding and justifying intermediate relationships without unit-specific application code. Require a trace for each step and a refusal when a required premise is unavailable. M-06 evaluates [investigation of missing prerequisites](ACTIVE-KNOWLEDGE-ACQUISITION.md#computational-prerequisites). This case remains unimplemented.
