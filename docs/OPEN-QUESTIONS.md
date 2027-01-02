# Open questions

Unresolved-question register. Questions and suggested answers are not accepted decisions. Revise drafts in [axioms](AXIOMS.md) or [architecture](ARCHITECTURE.md), and record accepted choices in [decisions](DECISIONS.md). Retain question history and link supporting [experiments](EXPERIMENTS.md).

## Q-001 — Truth and foundational axioms

**Partially resolved.** [D-004](DECISIONS.md#d-004--objective-reality-and-truth-seeking) establishes the objective. How can the system select independent checks, measure error against reality with incomplete access and detect shared systematic bias? Operational principles remain open.

How should the system determine what justifies accepting a claim as true, while allowing uncertainty, mistaken observations, contextual meaning, and later revision?

The project owner identified high-level axioms about truth as a central concern. The discussion suggested explicit truth conditions, traceable justification, dependence of deductions on premises, and permission to suspend judgment. These remain candidate principles; see [Axioms#Foundational axioms — unresolved](AXIOMS.md#foundational-axioms--unresolved).

Resolve the following before treating any axiom set as established:

- Which commitments are built into the kernel, and which can be learned?
- How are the context and conditions of a claim represented?
- How is support from observation, testimony, and deduction compared without confusing a report with a fact?
- What distinguishes false, unknown, ambiguous, and conflicting claims?
- How are sensor reliability and source reliability evaluated and revised?
- When should conflicting claims trigger further investigation or revision of existing beliefs?
- What evidence would support or challenge the proposed principles?

**Draft progress:** [Axioms#Draft v0.1 — Five candidate axioms](AXIOMS.md#draft-v01--five-candidate-axioms) proposes five commitments covering contextual claims, justified acceptance, conditional inference, suspended judgment and conflict, and dependency-aware revision. The initial four suggestions remain preserved there. This is a draft, not an accepted resolution.

**Next action:** Review A-001 through A-005 against counterexamples, then assess the provisional evidence policy and inference rules needed to evaluate the contradictory-testimony and disagreeing-probes scenarios in [Experiments](EXPERIMENTS.md). Record adoption only after an explicit decision.

## Q-002 — Evidence eligibility and acceptance

[E-012](EXPERIMENTS.md#e-012-offline-results) · Can independent records substantiate declared calibration, common influences and budget completeness when the reporting chain omits a shared dependency?

- [E-003](EXPERIMENTS.md#e-003-consensus-independence-test) now checks declared upstream overlap and late reattribution. How can independent checks expose concealed dependence? How should a checker revise one report’s upstream set while retaining history and preventing an obsolete attribution from returning on audit reversal?

**Status:** Open operational semantics. Automated provisional acceptance is an [accepted direction](DECISIONS.md#d-003--automated-learning-with-evidence-based-revision-protection); [EP-001–EP-005](AXIOMS.md#provisional-evidence-acceptance-policies) remain drafts related to A-001 through A-005.

- What makes a justification eligible to contribute current support, and what additional conditions warrant acceptance, rejection, or suspension?
- How should calibration, source reliability, uncertainty, and domain relevance be represented and updated without presuming any source infallible?
- When may testimony alone justify provisional acceptance? How do copied reports and unknown source dependence affect corroboration?
- Can conflicting evidence be outweighed, or must judgment always be suspended? What explanation must accompany that choice?
- Does the engine need numerical uncertainty initially, and how would any thresholds be justified?

- How should information freshness and source age affect support at a query's target time, independently of reporting or recording recency? When, if ever, is an explicit persistence assumption justified?

- What exact source/domain eligibility and teaching policies permit provisional acceptance without per-fact human review? How are policy assumptions and deferred checks exposed and versioned?
- How can the system assess and revise source reliability from demonstrated results without circularly using its existing beliefs as the sole measure of correctness? How are shared upstream sources and unknown independence handled?
- What counts as a material conflict, sufficient applicable support, or an appropriately rigorous challenge for each knowledge category, without arbitrary numerical confidence scores?

## Q-003 — Context, interpretation, and explicit negation

**Status:** Open. **Related draft:** A-001 and A-004 in [Axioms](AXIOMS.md).

- Which context fields are required for which types of claim, and how are missing fields or ambiguous meanings represented?
- How does the system discover that two claims concern the same entity, scope, and proposition rather than assuming their equivalence?
- How should changes to interpretation revise downstream conclusions without losing the original report?
- Which relations have a well-defined explicit negation? How do measurement intervals and graded categories affect contradiction detection?

- How should [the proposed time distinctions](COGNITIVE-KERNEL.md#time-in-knowledge-representation) be represented, including known, unknown, and partially established validity intervals, uncertain or inclusive/exclusive endpoints, clock precision, and overlap?
- How should a historical proposition, an atemporal proposition, and a time-dependent proposition be interpreted without treating missing temporal scope as timelessness or indefinite validity?

## Q-004 — Formal rules and conflict containment

**Status:** Open. **Related draft:** A-003 and A-004 in [Axioms](AXIOMS.md).

- Which inference semantics can retain conflicting evidence while preventing arbitrary unrelated conclusions?
- Should the prototype use a paraconsistent logic, consistent working subsets, or another approach? The draft's four evidence configurations do not settle this choice.
- What scoped completeness assumptions, if any, permit inference from missing information?
- How are deductive rules separated from defeasible induction and abduction, and how are changes to rules validated and versioned?

- Which inference rules preserve simultaneous validity, and which explicitly relate earlier and later states? How should rule validity and persistence assumptions constrain derived intervals without inventing missing temporal support?

## Q-005 — Revision, cycles, and reproducibility

**Status:** Open. **Related draft:** A-002, A-003, and A-005 in [Axioms](AXIOMS.md).

- How should the engine represent jointly necessary premises and alternative sufficient justifications efficiently?
- Which algorithm removes unsupported cycles while preserving independently grounded support, and what is its termination behavior?
- How do revisions to source reliability or interpretation propagate when those judgments themselves depend on affected evidence?
- What counts as an affected dependency, including negative premises and newly added support? How do bounded computation and unfinished revision appear in judgments?
- Is reproducibility for an identical ordered history sufficient, or must equivalent final evidence sets produce the same result regardless of arrival order?
- What audit history must be retained, and how can it be summarized without losing the ability to explain revisions?

- How should late reports, interval refinements, and corrections propagate through temporal dependencies while preserving unaffected historical knowledge? How are a world-state change and a correction of past belief distinguished in the revision record?
- What judgment history supports both queries about past reality and queries about what was believed at an earlier evaluation time, including delayed and out-of-order evidence?

- How should a changed eligibility policy or protection assignment trigger reevaluation of previously acquired claims, including historical queries and pending checks?
- How can significant revisions and reversals remain auditable without treating a restored state as newly verified knowledge or making continuous learning impractically expensive?

## Q-006 — Testing sufficiency and minimality

**Status:** Open. **Related draft:** A-001 through A-005 in [Axioms](AXIOMS.md).

- Can any candidate axiom be derived from the others? What additional commitment does each introduce?
- Which counterexample would demonstrate that a candidate is too strong, too weak, or missing a necessary constraint?
- What trusted initial commitments are unavoidable, and how will the prototype disclose them without confusing them with learned knowledge?
- What expected outcomes should be specified for missing evidence, duplicated testimony, mismatched contexts, unresolved conflict, faulty sensors, alternate support, unsupported cycles, and changes over time?
- Can the existing experiments test these commitments independently enough to identify which one fails? In particular, do the [E-001 temporal scenarios](EXPERIMENTS.md#e-001-temporal-reasoning-scenarios) distinguish unsupported persistence, missing temporal scope, and faulty revision?

Answers should lead to a revised draft or an explicit adoption decision supported by evidence. No empirical validation or proof of minimality is currently recorded.

## Q-007 - Moral commitments and action under uncertainty

**Status:** Open. **Related proposal:** [Architecture#Evidence, values, and action](ARCHITECTURE.md#evidence-values-and-action).

- Which moral commitments should govern the system's actions, and who can authorize changes to them?
- How should the system handle conflicts among commitments, such as protecting privacy and preventing harm?
- When facts are uncertain or commitments conflict, when may the system proceed, defer, or seek human judgment?

## Q-008 — Development layers and observation boundaries

**Status:** Open. **Related proposal:** [Development and observation interfaces](ARCHITECTURE.md#cognitive-development-and-knowledge-acquisition).

- Which mechanisms and commitments must be innate, and which can be acquired without embedding the expected domain answers in the interface?
- What common representation preserves the context, reliability, and interpretation of sensors, simulations, datasets, documents, testimony, and external perception outputs?
- What evidence distinguishes the kernel's own concept acquisition from semantics supplied by a teacher, adapter, or perception system? How can an external LLM perception component be kept optional and separate from runtime reasoning?
- How should the minimal-knowledge baseline be compared with inherited-knowledge learning without assuming that independent rediscovery is necessary or that imported claims are already accepted?
- What tests demonstrate operational understanding through use, transfer, and revision? What, if anything, could they establish about subjective experience?

- Which checks should run at acquisition, on task use, and on demand to make automated bootstrapping practical while exposing deferred verification and inherited bias?

## Q-009 — Software-engineering milestone and domain independence

**Status:** Open. **Related proposal:** [E-006](EXPERIMENTS.md#e-006--software-engineering-as-a-learning-domain).

- What smallest bounded task would exercise semantic solution construction, code generation, execution feedback, failure analysis, and retained learning?
- Which representations, language tools, and requirement interface are necessary, and how will their supplied knowledge be disclosed? No technology selection is implied.
- What checks beyond passing supplied tests would reveal overfitting or misunderstood requirements?
- What transfer task would show that the underlying kernel is domain-independent rather than a collection of programming-specific solvers?

## Q-010 — Creativity and long-term capability

**Status:** Open. **Related hypothesis:** [Creativity through existing mechanisms](COGNITIVE-KERNEL.md#creativity-as-a-capability-to-investigate).

- How should novelty, usefulness, and feasibility be evaluated relative to prior instruction and retained knowledge, rather than inferred from unfamiliar-looking output?
- Can composition, analogy, abstraction, and hypothetical reasoning yield meaningful creative generalization within practical search and memory budgets?
- What evidence would demonstrate autonomous concept formation and scalable reasoning beyond a bounded domain?
- How would general-purpose language and capability parity with Claude or ChatGPT be defined and benchmarked? Which capabilities would remain unmet even after success on software tasks?

## Q-011 — Revision protection and knowledge integrity

**Status:** Open mechanisms for the [accepted protection and integrity direction](DECISIONS.md#d-003--automated-learning-with-evidence-based-revision-protection).

- How are overlapping knowledge categories and L0–L3 protection assignments made, challenged, promoted, or demoted? Which aspects are independent scope and authorization dimensions rather than an ordered evidential scale?
- Who can authorize foundational or governing-policy changes, and which changes require separate evidence review? How can proposed commitments be distinguished from already adopted ones?
- How can rigorous revision protection resist coordinated poisoning without obstructing legitimate discovery, urgent suspension, or correction of highly established errors?
- How are definitions, attributed beliefs, and preferences isolated from shared empirical assertions while allowing legitimate changes in personal and semantic context?
- What threat assumptions and trusted baseline support signed baselines, versioned knowledge models, or append-only histories? What tampering can be detected, and what remains outside protection when an operator controls both software and baseline?
- How should attack recovery and reversal preserve audit evidence and affected temporal/derivation dependencies? What experiments distinguish poisoning resistance from merely refusing all new information?

## Q-012 — Scientific compilation and reuse

[E-012](EXPERIMENTS.md#e-012-offline-results) · Can a second reader invalidate only affected metrology rules across a changed clause or interpretation and reproduce a clean rebuild?

**Open.** Which [E-007](E-007.md#e-007-initial-ingestion-and-evaluation) mappings preserve entailment under local conflict? Which unsupported axioms invalidate a module boundary? How can a bounded lookup demonstrate coverage of new opposition and preserve all sufficient alternatives? What scale warrants persistent indexes, and which licensing constraints limit reproducibility?

## Q-013 — Research and task applicability

**Open.** How can the [task controller](ACTIVE-KNOWLEDGE-ACQUISITION.md) recognize an unknown prerequisite, safely interpret a manual, identify missing stages in demonstrations and select an independent falsification test? What evidence justifies generalizing a procedure across versions? When must cost, privacy or risk end the search or prevent retention?

## Q-014 — Shared publication and scalable reads

**Open.** Under the [storage proposal](STORAGE-ARCHITECTURE.md), which index can certify opposing coverage after a newly discovered origin link? What freshness and rollback rules should govern disconnected readers after a critical correction? How should expert review, public challenges and disclosure restrictions interact? Which measured workload would justify moving beyond local persistence, and which percentile should govern each target?

## Q-015 — Ontology boundaries

[E-012](EXPERIMENTS.md#e-012-offline-results) · Which QUDT correspondences preserve distinctions among a reported value, an observation and a measurement result across publishers?

**Partially investigated.** The [occurs in review](E-007.md#occurs-in-review) leaves 0000066 unresolved across releases. What verified context model allows temporally qualified part chains? Can a boundary or coextensive region discriminate between the two readings? [E-009](EXPERIMENTS.md#e-009-role-separated-units) isolated class slots while retaining individual provenance. Which external restrictions, prefix versions and independent dimensional evidence must be checked before arithmetic? How can a dependency change reopen conversion review even when the extracted class graph is isomorphic?

[E-011](EXPERIMENTS.md#e-011-offline-release-check) reopened one length judgment under the January correction while the class answers stayed fixed. How can a new correspondence be licensed when the prefix definition contains unfamiliar wording or a vector is insufficient to distinguish the kinds? What evidence establishes an exact non-decimal interval without admitting compound or offset operations?

**Original questions.** What test of incoming as well as outgoing axioms licenses a shared property mapping across RO and BFO? When do inverse differences indicate aliases, temporal specialization or a genuine exclusion? How should membership, restrictions and property context survive grounding without inventing missing witnesses? Can revisions add paths beyond the initial rule domain without stale conclusions?

## Q-016 — Knowledge operations

**Partially exercised.** [E-008](EXPERIMENTS.md#e-008-local-knowledge-lifecycle) used a local registry and an operator gate for research. Which channels, polling intervals, attribution and signature requirements apply per publisher? Who approves replacements or scope exceptions under Q-011 and Q-015? Which retention rules, historical runtime archives and restore objectives are required? How should moved tags and withdrawals affect readers? Which dependency evidence would justify incremental execution under Q-005? Q-014 tracks disconnected readers.

## Stage 3 contract boundaries

The [Stage 3 draft](COGNITIVE-KERNEL.md#stage-3-minimal-cognitive-kernel-specification) proposes full rebuilding, finite instants and frozen opposition checks. Does blocking a clean deduction because of an opposing route through a disputed premise cause excessive suspension? Can incremental evaluation reproduce all exclusions, alternatives and pending states?

Use the [bounded checks](EXPERIMENTS.md#stage-2-contract-checks) to assess these questions within Q-002 through Q-005 and Q-011.

- How should a newly introduced opposing claim trigger reevaluation when the previous explanation referenced only positive support? Which absence and scope checks must be tracked?
- When a governed rule is challenged, what may be suspended immediately while replacement awaits authorization? How should readers see pending reevaluation across snapshots?
- Which bounded rule fragment and time comparisons suffice for incompatible scores and uncertain probe intervals? What trace distinguishes an exhausted search from complete failure to match?

## Existing research questions

The following questions are carried forward from the original project note. All remain open.

- Which cognitive operations and representations are genuinely primitive, and which can be derived?
- Can new relation types be discovered rather than merely instantiated from a fixed ontology?
- How can the system identify the difference between a correlation and a causal relationship?
- How should it represent contextual, incomplete, inconsistent, and uncertain information?
- How can competing hypotheses be tested efficiently without exhaustive search?
- Can the same grounded representation support perception, planning, reasoning, and language?
- How can increasingly abstract concepts inherit meaning from grounded observations?
- How much knowledge must be supplied by teachers versus discovered independently?
- How can a small kernel remain verifiable as learned concepts and rules grow in complexity?
- What empirical evidence would distinguish genuine autonomous concept formation from the rediscovery of structure built into the environment?

## Tracking resolution

For each future resolution, preserve the question, record the date and evidence, and link the relevant decision, architecture section, or experiment. A proposed answer does not close a question by itself.
