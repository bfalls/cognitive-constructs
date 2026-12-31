# Cognitive Constructs

Deterministic Cognitive AI is an exploratory research project investigating whether explicit, grounded knowledge and formally defined cognitive operations can support learning and reasoning without an LLM at runtime. An LLM may serve as an optional teacher.

This repository, `bfalls/cognitive-constructs`, is the single authoritative source for project documentation, as adopted in [D-002](docs/DECISIONS.md#d-002--adopt-repository-based-documentation). Start here and follow the relevant working documents.

## Documentation

| Document | Purpose |
| --- | --- |
| [Vision](docs/VISION.md) | Goals, developmental motivation, prior work, and references. |
| [Architecture](docs/ARCHITECTURE.md) | Components, terminology, grounding, learning, and values proposal. |
| [Axioms](docs/AXIOMS.md) | Five draft principles for truth, evidence, and belief revision, with their discussion history. |
| [Cognitive kernel](docs/COGNITIVE-KERNEL.md) | Candidate primitives and the proposed minimal kernel. |
| [Decisions](docs/DECISIONS.md) | Accepted decisions and supersession history. |
| [Experiments](docs/EXPERIMENTS.md) | Experiment proposals, candidate domains, evaluation criteria, and future run records. |
| [Open questions](docs/OPEN-QUESTIONS.md) | Unresolved scientific, philosophical, and technical issues. |
| [Status](docs/STATUS.md) | Current state and next research steps. |
| [Agent instructions](AGENTS.md) | Discussion handoffs, evidence discipline, and repository working rules. |

## Working in this repository

Read [status](docs/STATUS.md) before choosing the next task and [agent instructions](AGENTS.md) before editing. Research content remains exploratory; the adopted documentation decisions do not adopt the draft axioms or implementation choices.

The reserved [src](src/), [tests](tests/), and [experiments](experiments/) directories contain only placeholders. See [experiment plans](docs/EXPERIMENTS.md) before conducting work. Existing [MIT licensing](LICENSE) and `.gitattributes` are retained.
