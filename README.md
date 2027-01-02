# Cognitive Constructs

Deterministic Cognitive AI is an exploratory research project investigating whether explicit, grounded knowledge and formally defined cognitive operations can support learning and reasoning without an LLM at runtime. An LLM may serve as an optional teacher.

This repository, `bfalls/cognitive-constructs`, is the single authoritative source for project documentation, as adopted in [D-002](docs/DECISIONS.md#d-002--adopt-repository-based-documentation). Start here and follow the relevant working documents.

Start with [current work](docs/STATUS.md), [accepted decisions](docs/DECISIONS.md) or the [knowledge lifecycle runbook](docs/KNOWLEDGE-OPERATIONS.md#normal-operation). For measurements and negative results see the [experiment register](docs/EXPERIMENTS.md#register).

## Documentation

| Document | Purpose |
| --- | --- |
| [Vision](docs/VISION.md) | Goals, developmental motivation, prior work, and references. |
| [Architecture](docs/ARCHITECTURE.md) | Components, terminology, grounding, learning, and values proposal. |
| [Storage architecture](docs/STORAGE-ARCHITECTURE.md) | Proposed shared releases, local reasoning, candidate stores and scalability checks. |
| [Foundational World Model](docs/FOUNDATIONAL-WORLD-MODEL.md) | Scientific sources, proposed compilation contracts and semantic checks. |
| [Knowledge operations](docs/KNOWLEDGE-OPERATIONS.md) | Local CLI, experimental Silver activation, offline replay and recovery. |
| [E-007](docs/E-007.md) | Scientific study plan, ingestion, semantic review, inspector measurements and units screen. |
| [Active knowledge acquisition](docs/ACTIVE-KNOWLEDGE-ACQUISITION.md) | Proposed research, task reasoning, retention and vehicle evaluation. |
| [Axioms](docs/AXIOMS.md) | Accepted A-000 and five draft principles for truth, evidence, and belief revision, with their discussion history. |
| [Cognitive kernel](docs/COGNITIVE-KERNEL.md) | Candidate primitives and the first executable kernel. |
| [Decisions](docs/DECISIONS.md) | Accepted decisions and supersession history. |
| [Experiments](docs/EXPERIMENTS.md) | Experiment proposals, candidate domains, evaluation criteria, and run records. |
| [Open questions](docs/OPEN-QUESTIONS.md) | Unresolved scientific, philosophical, and technical issues. |
| [Status](docs/STATUS.md) | Current state and next research steps. |
| [Agent instructions](AGENTS.md) | Discussion handoffs, evidence discipline, and repository working rules. |

## Working in this repository

Read [status](docs/STATUS.md) before choosing the next task and [agent instructions](AGENTS.md) before editing. Use [decisions](docs/DECISIONS.md) to distinguish adopted directions from proposals and [experiments](docs/EXPERIMENTS.md) to check what was measured.

## Try your own evidence

From the repository root run `python3 -B -m experiments.console` with Python 3.11+. This local evaluation tool starts empty. Type `help` for commands. Inputs and history live in memory until you quit.

Enter these lines one at a time, substituting your own temperatures.

```text
probe A -2.0
probe B 3.0
why below 1
why alert 1
evidence
withdraw 2 failed calibration
why alert 1
back
why alert 1
latest
restore 2
```

A and B measure the same sample at instant 1 by default. Each reading spans ±0.1 °C. Try `probe A -0.1 2` at a new instant, then `why below 2` to see what happens when the range touches zero. A conflict means both sides have support. An unknown alert means the rules give no settled answer either way.

For scores, enter `score 16:05 21 17`, then `why lead 16:05`. Enter a different score at the same time to challenge it. The advantage cycle applies at 14:00 and the lead-loss rule compares 14:00 with 14:30. Score reports apply only at the reported time.

Each new report adds evidence. Use `evidence` for report IDs, `withdraw ID` to exclude an old reading and `restore ID` to reinstate it. Use `show` for question numbers and `why NUMBER` for the rules and evidence. Browse with `history`, `go 2`, `back` and `forward`. Return with `latest` before editing. Type `quit` to end the session.

For an optional replay, run `python3 -B -m experiments.console < experiments/sample.txt`. Edit the [sample script](experiments/sample.txt) or paste its commands into a fresh session. If you change the sequence, check report IDs before withdrawing.

## Run the bounded kernel experiments

From the repository root with Python 3.11+ run `python3 -B -m unittest discover -s tests -v`. Only the standard library is required. [Kernel](src/kernel.py) contains the generic in-memory evaluator. [Fixtures](experiments/fixtures.py) supply score and probe rules. [Tests](tests/test_kernel.py) supply controls and external expectations. [Results](docs/EXPERIMENTS.md#execution-records) describe the limits of these cases.

[Experiments](experiments/) contains the local console, shared fixtures and sample. See [experiment plans](docs/EXPERIMENTS.md) before conducting work. Existing [MIT licensing](LICENSE) and `.gitattributes` are retained.

## Replay E-007

Follow the [isolated installation and replay guide](experiments/e007/README.md) for the pinned BFO and RO cores. This study uses RDFLib in a separate evaluation environment. The existing kernel tests and console still use only the standard library. See [results](docs/E-007.md#e-007-initial-scientific-ingestion) for the fragment and limitations.

## Scientific Knowledge Workbench

Start the local inspector with `pnpm inspector` or `npm run inspector`. The [twelve browser exercises](experiments/inspector/README.md#workbench-walkthrough) cover scientific vocabulary, conversion grants, private measurement review and historical refusals. [Registry selection and validation](experiments/inspector/README.md#reader-scope) explains the required local artifacts. The synthetic pair tests the measurement reader. The next scientific task is [a published worked measurement](docs/STATUS.md#next-action).

## Inspect E-007 locally

Use the [workbench launch instructions](experiments/inspector/README.md#launch) to inspect a bounded neighborhood from real Silver data. Compare [source interpretations](docs/E-007.md#occurs-in-review), trace separately authorized deductions and examine [resource limits](docs/E-007.md#e-007-source-comparison-and-inspection). This local inspection index is disposable.

## Operate a local knowledge baseline

Start with the [offline build and publication walkthrough](docs/KNOWLEDGE-OPERATIONS.md#normal-operation) or [repeat the UO comparison](docs/KNOWLEDGE-OPERATIONS.md#repeat-the-historical-comparison). Use the same environment as E-007. Read [E-008](docs/EXPERIMENTS.md#e-008-local-knowledge-lifecycle) for evidence and limitations.

```sh
.venv/bin/python -B -m experiments.knowledge --help
.venv/bin/python -B -m unittest experiments.knowledge.test_lifecycle
```

The lifecycle tests need the two E-007 Bronze files locally. They use temporary registries and mocked publisher responses. Run the [kernel controls](#run-the-bounded-kernel-experiments) separately.
