# Open questions

Unresolved-question register. Questions and suggested answers are not accepted decisions. Revise drafts in [axioms](AXIOMS.md) or [architecture](ARCHITECTURE.md), and record accepted choices in [decisions](DECISIONS.md). Retain question history and link supporting [experiments](EXPERIMENTS.md).

## Q-001 — Truth and foundational axioms

**Status:** Open. **Priority:** Next research focus.

How should the system determine what justifies accepting a claim as true, while allowing uncertainty, mistaken observations, contextual meaning, and later revision?

The project owner identified high-level axioms about truth as a central concern. The discussion suggested explicit truth conditions, traceable justification, dependence of deductions on premises, and permission to suspend judgment. These remain candidate principles; see [Architecture#Foundational axioms — unresolved](AXIOMS.md#foundational-axioms--unresolved).

Resolve the following before treating any axiom set as established:

- Which commitments are built into the kernel, and which can be learned?
- How are the context and conditions of a claim represented?
- How is support from observation, testimony, and deduction compared without confusing a report with a fact?
- What distinguishes false, unknown, ambiguous, and conflicting claims?
- How are sensor reliability and source reliability evaluated and revised?
- When should conflicting claims trigger further investigation or revision of existing beliefs?
- What evidence would support or challenge the proposed principles?

**Draft progress:** [Architecture#Draft v0.1 — Five candidate axioms](AXIOMS.md#draft-v01--five-candidate-axioms) proposes five commitments covering contextual claims, justified acceptance, conditional inference, suspended judgment and conflict, and dependency-aware revision. The initial four suggestions remain preserved there. This is a draft, not an accepted resolution.

**Next action:** Review A-001 through A-005 against counterexamples, then specify the evidence policy and inference rules needed to evaluate the contradictory-testimony and disagreeing-probes scenarios in [Experiments](EXPERIMENTS.md). Record adoption only after an explicit decision.

## Q-002 — Evidence eligibility and acceptance

**Status:** Open. **Related draft:** A-002 and A-004 in [Axioms](AXIOMS.md).

- What makes a justification eligible to contribute current support, and what additional conditions warrant acceptance, rejection, or suspension?
- How should calibration, source reliability, uncertainty, and domain relevance be represented and updated without presuming any source infallible?
- When may testimony alone justify provisional acceptance? How do copied reports and unknown source dependence affect corroboration?
- Can conflicting evidence be outweighed, or must judgment always be suspended? What explanation must accompany that choice?
- Does the engine need numerical uncertainty initially, and how would any thresholds be justified?

## Q-003 — Context, interpretation, and explicit negation

**Status:** Open. **Related draft:** A-001 and A-004 in [Axioms](AXIOMS.md).

- Which context fields are required for which types of claim, and how are missing fields or ambiguous meanings represented?
- How does the system discover that two claims concern the same entity, scope, and proposition rather than assuming their equivalence?
- How should changes to interpretation revise downstream conclusions without losing the original report?
- Which relations have a well-defined explicit negation? How do measurement intervals and graded categories affect contradiction detection?

## Q-004 — Formal rules and conflict containment

**Status:** Open. **Related draft:** A-003 and A-004 in [Axioms](AXIOMS.md).

- Which inference semantics can retain conflicting evidence while preventing arbitrary unrelated conclusions?
- Should the prototype use a paraconsistent logic, consistent working subsets, or another approach? The draft's four evidence configurations do not settle this choice.
- What scoped completeness assumptions, if any, permit inference from missing information?
- How are deductive rules separated from defeasible induction and abduction, and how are changes to rules validated and versioned?

## Q-005 — Revision, cycles, and reproducibility

**Status:** Open. **Related draft:** A-002, A-003, and A-005 in [Axioms](AXIOMS.md).

- How should the engine represent jointly necessary premises and alternative sufficient justifications efficiently?
- Which algorithm removes unsupported cycles while preserving independently grounded support, and what is its termination behavior?
- How do revisions to source reliability or interpretation propagate when those judgments themselves depend on affected evidence?
- What counts as an affected dependency, including negative premises and newly added support? How do bounded computation and unfinished revision appear in judgments?
- Is reproducibility for an identical ordered history sufficient, or must equivalent final evidence sets produce the same result regardless of arrival order?
- What audit history must be retained, and how can it be summarized without losing the ability to explain revisions?

## Q-006 — Testing sufficiency and minimality

**Status:** Open. **Related draft:** A-001 through A-005 in [Axioms](AXIOMS.md).

- Can any candidate axiom be derived from the others? What additional commitment does each introduce?
- Which counterexample would demonstrate that a candidate is too strong, too weak, or missing a necessary constraint?
- What trusted initial commitments are unavoidable, and how will the prototype disclose them without confusing them with learned knowledge?
- What expected outcomes should be specified for missing evidence, duplicated testimony, mismatched contexts, unresolved conflict, faulty sensors, alternate support, unsupported cycles, and changes over time?
- Can the existing experiments test these commitments independently enough to identify which one fails?

Answers should lead to a revised draft or an explicit adoption decision supported by evidence. No empirical validation or proof of minimality is currently recorded.

## Q-007 - Moral commitments and action under uncertainty

**Status:** Open. **Related proposal:** [Architecture#Evidence, values, and action](ARCHITECTURE.md#evidence-values-and-action).

- Which moral commitments should govern the system's actions, and who can authorize changes to them?
- How should the system handle conflicts among commitments, such as protecting privacy and preventing harm?
- When facts are uncertain or commitments conflict, when may the system proceed, defer, or seek human judgment?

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
