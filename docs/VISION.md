# Vision

Exploratory research first captured on December 29, 2026. Goals and inspirations are preserved here; they are not demonstrated capabilities. Start at the [README](../README.md); see [status](STATUS.md) for current state.

## Vision

Explore an alternative to large language models (LLMs) in which intelligence develops through an explicit, evolving representation of knowledge, grounded experience, and formally defined reasoning operations.

The goal is not to build a better chatbot or simply augment an LLM with a knowledge graph. It is to investigate whether a general-purpose reasoning engine can acquire knowledge, develop its own concepts, discover relationships, evaluate evidence, correct misconceptions, and communicate through natural language without depending on an LLM at runtime.

An LLM could act as a teacher during development, not as the intelligence itself.

[A-000](AXIOMS.md#a-000--objective-reality-and-truth-seeking) commits the project to representing reality as accurately as possible. A model can reason consistently from mistaken premises. Testing its predictions against independent observations and correcting errors are therefore central research goals.

The [development sequence](ARCHITECTURE.md#development-sequence) begins with inherited scientific knowledge that can be checked and corrected. For unfamiliar tasks the aim is to recognize what is missing, investigate it and retain only useful learning with its grounds. A practical measure of understanding is whether a proposed action can be justified or challenged when the configuration changes.

## Origins of the idea

### ThoughtTreasure

Erik T. Mueller's ThoughtTreasure, developed in the 1990s, is an early example of explicit commonsense knowledge representation and natural language processing. It includes an ontology, assertions, reasoning agents, and English and French language capabilities. Its published description reports approximately 25,000 concepts, 50,000 assertions, and 55,000 English and French lexical entries.

The original inspiration is its separation of concepts from the languages used to express them. A concept can retain its identity and relationships regardless of whether its name is expressed in English or French.

Unlike a conventional LLM, the knowledge in this approach can be inspected and modified directly. The opportunity is to investigate how such knowledge might be acquired and organized autonomously, rather than relying entirely on a manually constructed ontology.

### Learning like a human baby

The proposed refinement is to use the baby analogy for cognitive development: acquiring concepts, testing expectations, correcting beliefs, and building abstractions. It does not require reproducing human sensory organs, biological development, or childhood. An initially empty acquired knowledge base remains a useful controlled experiment, not a requirement to rediscover established human knowledge before doing useful work.

The system would begin with a small set of innate cognitive mechanisms and explicitly identified foundational commitments, then learn through instruction, experience, and reasoning. The proposed [development layers and observation interfaces](ARCHITECTURE.md#cognitive-development-and-knowledge-acquisition) distinguish supplied structure from what is acquired or discovered.

A possible developmental cycle:

1. Observe the environment.
2. Identify recurring patterns and distinguish entities.
3. Form concepts and propose relationships.
4. Generate competing hypotheses.
5. Test hypotheses through observation or intervention.
6. Retain supported knowledge and revise unsupported beliefs.
7. Compose existing concepts into higher-level abstractions.

An important objective is to distinguish concepts the system discovers independently from concepts implicitly supplied through its sensors, representation, simulation, or teacher.

### JEPA and world models

Yann LeCun's Joint Embedding Predictive Architecture (JEPA) is relevant because it learns abstract representations and predicts in representation space instead of reconstructing every detail of an observation or predicting the next language token.

JEPA and the proposed architecture share an interest in learning world models through observation. However, JEPA relies on learned numerical representations and prediction. The proposed system would explore explicit, inspectable concepts, relationships, and reasoning operations. JEPA may inform the design but is not a required dependency.

## Rapid bootstrapping and continuous development

[Accepted direction D-003](DECISIONS.md#d-003--automated-learning-with-evidence-based-revision-protection) is to bootstrap useful inherited knowledge rapidly and support continuous learning from the outset. Human approval of every acquired fact is not required. Verify information during acquisition when practical, with deeper verification on demand; policy-based provisional acceptance must retain its assumptions and remain open to challenge. See [the learning architecture](ARCHITECTURE.md#automated-acquisition-and-continuous-learning).

The owner's aspirational one-year objective is a system capable of truthful conversation and correct software construction. This is a motivating research target, not a validated schedule, guaranteed capability, or claim that unrestricted language and software correctness have been solved. Concrete scope, success criteria, and feasibility still require specification and experiments.

## Operational understanding and long-term ambition

**Status: Provisional research direction.** Operational understanding means being able to use a concept to explain, predict, reason, or solve tasks and to revise that use when evidence changes. Useful knowledge need not depend on firsthand physical sensory experience. Describing chocolate or pain from reports does not establish subjective experience; consciousness and felt experience are not prerequisites adopted by this project.

The long-term objective includes problem solving, software construction, and creative work comparable in breadth to tools such as Claude and ChatGPT, without depending on an LLM as the runtime reasoning engine. Capability parity is unproven and has no established schedule or benchmark definition. General-purpose natural language, autonomous concept formation, creativity, and scalable reasoning remain significant research challenges. Determinism provides repeatability under defined conditions, not correctness or general intelligence.

A proposed milestone is to investigate a self-learning software engineering system over a domain-independent cognitive kernel. Software engineering is a candidate experimental domain, not a redefinition of the product as a coding assistant. See the [experiment proposal](EXPERIMENTS.md#e-006--software-engineering-as-a-learning-domain) and [current status](STATUS.md).

Research basis: the “refine the baby analogy rather than abandon it” discussion in [Cognitive Kernel Architecture](https://chatgpt.com/c/6b35a192-6d28-83e8-b3da-b6def6827824). Later adoption of specific learning directions is recorded in [D-003](DECISIONS.md#d-003--automated-learning-with-evidence-based-revision-protection); the remaining recommendations are provisional.

## References and related work

- Erik T. Mueller, [ThoughtTreasure source code](https://github.com/eriktmueller/thoughttreasure).
- Erik T. Mueller, [A database and lexicon of scripts for ThoughtTreasure](https://arxiv.org/abs/cs/0003004).
- James Martin, [System Design from Provably Correct Constructs](https://openlibrary.org/books/OL21139674M/System_design_from_provably_correct_constructs). The catalog lists a 1984 edition heading and a 1985 publication citation; the exact publication year of the remembered copy has not been established.
- Yann LeCun, [A vision for AI systems that learn and reason like animals and humans](https://ai.meta.com/blog/yann-lecun-advances-in-ai-research).
- Meta AI, [The first AI model based on LeCun's JEPA vision](https://ai.meta.com/blog/yann-lecun-ai-model-i-jepa).
- Stevan Harnad, [The Symbol Grounding Problem](https://www.southampton.ac.uk/~harnad/Papers/Harnad/harnad90.sgproblem.html), 1990.
- Jon Doyle, [A Truth Maintenance System](https://doi.org/10.1016/0004-3702(79)90008-0), 1979.
- Related systems to investigate: [OpenCog AtomSpace](https://github.com/opencog/atomspace), [OpenCog Hyperon](https://hyperon.opencog.org/), and [Attempto Controlled English](https://attempto.ifi.uzh.ch/).
