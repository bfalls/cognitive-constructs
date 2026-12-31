# Vision

Exploratory research first captured on December 29, 2026. Goals and inspirations are preserved here; they are not demonstrated capabilities. Start at the [README](../README.md); see [status](STATUS.md) for current state.

## Vision

Explore an alternative to large language models (LLMs) in which intelligence develops through an explicit, evolving representation of knowledge, grounded experience, and formally defined reasoning operations.

The goal is not to build a better chatbot or simply augment an LLM with a knowledge graph. It is to investigate whether a general-purpose reasoning engine can acquire knowledge, develop its own concepts, discover relationships, evaluate evidence, correct misconceptions, and communicate through natural language without depending on an LLM at runtime.

An LLM could act as a teacher during development, not as the intelligence itself.

## Origins of the idea

### ThoughtTreasure

Erik T. Mueller's ThoughtTreasure, developed in the 1990s, is an early example of explicit commonsense knowledge representation and natural language processing. It includes an ontology, assertions, reasoning agents, and English and French language capabilities. Its published description reports approximately 25,000 concepts, 50,000 assertions, and 55,000 English and French lexical entries.

The original inspiration is its separation of concepts from the languages used to express them. A concept can retain its identity and relationships regardless of whether its name is expressed in English or French.

Unlike a conventional LLM, the knowledge in this approach can be inspected and modified directly. The opportunity is to investigate how such knowledge might be acquired and organized autonomously, rather than relying entirely on a manually constructed ontology.

### Learning like a human baby

The longer-term ambition is a system that starts with little or no acquired knowledge and develops through experience, analogous to the development of a human infant.

This does not mean starting without structure. A newborn has innate biological capabilities. An artificial system could likewise begin with a small set of cognitive mechanisms, sensory interfaces, and learning objectives, while its acquired concepts and beliefs remain initially empty.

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

## References and related work

- Erik T. Mueller, [ThoughtTreasure source code](https://github.com/eriktmueller/thoughttreasure).
- Erik T. Mueller, [A database and lexicon of scripts for ThoughtTreasure](https://arxiv.org/abs/cs/0003004).
- James Martin, [System Design from Provably Correct Constructs](https://openlibrary.org/books/OL21139674M/System_design_from_provably_correct_constructs). The catalog lists a 1984 edition heading and a 1985 publication citation; the exact publication year of the remembered copy has not been established.
- Yann LeCun, [A vision for AI systems that learn and reason like animals and humans](https://ai.meta.com/blog/yann-lecun-advances-in-ai-research).
- Meta AI, [The first AI model based on LeCun's JEPA vision](https://ai.meta.com/blog/yann-lecun-ai-model-i-jepa).
- Stevan Harnad, [The Symbol Grounding Problem](https://www.southampton.ac.uk/~harnad/Papers/Harnad/harnad90.sgproblem.html), 1990.
- Jon Doyle, [A Truth Maintenance System](https://doi.org/10.1016/0004-3702(79)90008-0), 1979.
- Related systems to investigate: [OpenCog AtomSpace](https://github.com/opencog/atomspace), [OpenCog Hyperon](https://hyperon.opencog.org/), and [Attempto Controlled English](https://attempto.ifi.uzh.ch/).
