# Foundational World Model

**Authoritative working specification, proposed design.** The owner endorsed investigating inherited scientific knowledge and staging acquisition and compilation. [D-005](DECISIONS.md#d-005--foundational-world-model-research) records the boundary. The first E-007 trial evaluated two small scientific modules. No standing baseline has been published. See [E-007](#e-007-initial-ingestion-and-evaluation) for the remaining gates.

**Research provenance.** [Kernel Design and Cognitive Models](https://chatgpt.com/c/6b35f3f0-3384-83e8-8629-7d63c964e701), from “1. Proposed Foundational World Model architecture” through the closing handoff. The owner asked how to optimize a large collection without spending hours rechecking arithmetic or silently inventing a step in a repair. That motivates separate tests of semantic fidelity, justified reuse and retrieval coverage. The [task specification](ACTIVE-KNOWLEDGE-ACQUISITION.md) owns on-demand research and retention.

## What belongs in a baseline

The Foundational World Model supplies inherited concepts and evaluated domain knowledge. The [kernel](COGNITIVE-KERNEL.md#first-executable-slice) supplies evaluation and revision procedures. Keep the scientific content replaceable independently of the mechanisms. Keep personal reports, task hypotheses and core commitments separately scoped.

Distinguish a proof relative to axioms, an exact definition such as a metre expressed in centimetres, a revisable empirical classification, and a model prediction conditional on pressure, composition and measurement regime. A measurement expressed in exact units can still be uncertain. A water phase claim needs conditions. A formal consistency check cannot establish empirical accuracy.

### Measurement interpretation

[E-012](EXPERIMENTS.md#e-012-offline-results) binds a reviewed local interpretation to one scientific release. The [VIM](https://doi.org/10.59161/jcgm200-2012) supplies vocabulary. The [GUM](https://doi.org/10.59161/jcgm100-2008e) and [amendment](https://doi.org/10.59161/jcgm100-amd-2026) constrain the model. [BIPM SI tables and scoped QUDT records](EXPERIMENTS.md#e-011-evidence-and-limits) provide the conversion basis and schema context. Each [clause](../experiments/knowledge/metrology/anchors.json) has a publisher, location and artifact. [Local relationships and permissions](../experiments/knowledge/metrology/profile.json) carry separate justification. Schema correspondence alone grants no calculation.

A measurand identifies a particular property of a bearer under stated conditions and orientation. A reported quantity value pairs a numerical expression with a unit. An event identifies when and how the property was measured. Several statements can report one event. Preserve the original statement, reporter, dependencies, procedure, instrument and calibration chain alongside each derived view. Keep this testimony within the caller’s evidence scope.

- A change of unit scales values, reference differences and endpoints by the licensed positive ratio. Widths and resolution scale by its magnitude. Factors and stated coverage retain their meaning. Preserve missing fields. Signed current needs a direction. A nonnegative extent can still have a negative difference from a reference.
- Precision here records a reported replicate dispersion with conditions and count. Resolution describes the instrument. Accuracy is qualitative. A reported difference uses the supplied reference. None implies a known true value. Keep standard and expanded uncertainty distinct. Exact rational representation preserves the stated number without improving the measurement.
- Compare the same measurand, conditions, direction, instant and procedure in a common unit. Only warranted closed enclosures license guaranteed intersection, subtraction or exclusion. Coverage intervals describe statistical overlap or separation. Tolerance limits express requirements. Overlap never establishes equality.
- For the linear difference x − y, require the scoped report pair, complete stated budget, sensitivities (+1, −1), assumptions and explicit feasible covariance in squared output units. GUM §5.2 gives variance u₁² + u₂² − 2 cov(x,y). Retain an irrational standard uncertainty as a symbolic root. Zero covariance needs its own declaration. Shared origins need explicit treatment. The model remains conditional on supplied evidence.

### Research sources and their limits

These are candidate inputs and primary references. Check each specific artifact, release, dependency and redistribution license at acquisition. A project homepage alone cannot pin a build.

| Research input | Proposed use and check |
| --- | --- |
| [Basic Formal Ontology 2020](https://github.com/BFO-ontology/BFO-2020), [Relation Ontology](https://obofoundry.org/ontology/ro), [OBO Foundry](https://obofoundry.org/) | Start by examining BFO categories and RO identifiers and definitions. Compare the actual imported BFO version with the RO dependency. Reuse compatible identifiers. Assess individual axioms before licensing any inference. |
| [ChEBI downloads](https://www.ebi.ac.uk/chebi/downloads), [Gene Ontology releases](https://geneontology.org/docs/download-ontology/) | Compare chemical entities and biological processes. Track which ontology variant includes imports or inferred classifications. Keep chemical structure, class membership and biological role distinct. |
| [QUDT](https://qudt.org/), [BIPM SI defining constants](https://www.bipm.org/en/measurement-units/si-defining-constants/) | Compare quantity kinds, units, dimensions and conversions against SI definitions. Distinguish defined constants from experimental estimates. Check scale, offsets and uncertainty before comparisons. |
| [NCBI Taxonomy guide](https://www.ncbi.nlm.nih.gov/guide/taxonomy/), [NCBI Datasets](https://www.ncbi.nlm.nih.gov/datasets/taxonomy/), [Catalogue of Life](https://www.catalogueoflife.org/data/download) | Evaluate taxonomic coverage, names, synonyms, lineage, merged or retired IDs and differing classifications. Preserve authority and release for each view. The datasets page challenged automated access. Confirm archive contents and rights before use. |

For a concrete comparison, inspect [ChEBI’s release pipeline](https://www.vliz.be/imisdocs/publications/418238.pdf) and its use of dbt for export. Its transformation checks suggest controls for a builder. They do not validate the proposed cognitive semantics. Compare [OBO versioning](https://obofoundry.org/principles/fp-004-versioning.html) and [relation reuse](https://obofoundry.org/principles/fp-007-relations.html) before minting local terms.

### Interchange and transformation

- Use [RDF 1.1](https://www.w3.org/TR/rdf11-concepts/) to interpret graph terms and [OWL 2](https://www.w3.org/TR/owl-primer/) to identify logical commitments. Compare [OWL profiles](https://www.w3.org/TR/owl2-profiles/) including EL for classification, QL for query rewriting and RL for rule-oriented processing. A restricted compiler still needs its own tested mapping. OWL’s open world permits missing information. Its classical entailment cannot directly implement Stage 3 conflict handling.
- Try [ROBOT](https://robot.obolibrary.org/) for extraction, conversion, merging, checks and reporting. Compare [OBO Graphs](https://github.com/geneontology/obographs) as a developer-friendly interchange format against original axioms. Check annotations, imports and restrictions before and after extraction. An extracted module can omit context.
- Use [SHACL](https://www.w3.org/TR/shacl/) to check required fields and graph constraints. A failed shape identifies a data issue. It supplies no explicit negative world claim. Map entities, activities, agents and derivation chains with [PROV-O](https://www.w3.org/TR/prov-o/). Shared identifiers aid investigation. Provenance completeness and actual independence need separate checks.

## From scientific releases to kernel inputs

**Knowledge compilation** means converting an identified release into reproducible, traceable claims and licensed inference inputs while accounting for every semantic change. Keep acquisition separate from interpretation and evaluation so a revised mapping can be tested against identical source bytes.

### Bronze acquisition

Follow the [source lock and acquisition procedure](KNOWLEDGE-OPERATIONS.md#bronze-acquisition). The [E-007 replay guide](../experiments/e007/README.md) documents the bounded implementation.

### Silver compilation

Parse in a versioned environment. Resolve identifiers and interpretation, preserve original expressions, apply audited mappings, check signatures, then account for each input as supported, metadata, deferred or quarantined. Report unsupported constructs and every lossy transformation. Preserve conflicts and alternative mappings. Quarantine affected inferences when an omitted condition could change their meaning.

| Proposed logical records | Required distinctions |
| --- | --- |
| Entity, Identifier, Relation | Stable internal ID and version, individual or class, source IRI, aliases and language, subject and argument roles, type and unit constraints, relation direction, inverse and authorized properties. |
| Assertion, Evidence | Separate signed interpreted content from each bearing report. Record domain, time, conditions, validity, scope, original location, evidence type, observation time, uncertainty, and whether supplied or inferred. |
| SourceRelease, ProvenanceEdge | Pin artifacts and import paths, primary inputs, relays, shared dependencies, transformer version, activity and unresolved origins. |
| Rule, Justification | Identity and authority for use, guards, bindings, premise versions, assumptions, computational operations, sufficient bundles and alternate routes. |
| Judgment, Revision | Both sides, warrant, exclusions, completeness, policy and baseline versions, actor, cause, affected dependencies and before/after references. |

Entity, property, relation, process, state and quantity are candidate mapping roles. They can overlap. A process may have participants, preconditions and effects. A state may hold only over an interval. Preserve gaps, alternatives and necessary versus sufficient conditions for [later planning](ACTIVE-KNOWLEDGE-ACQUISITION.md#planning-and-verification).

Start with named subclass edges, explicit instance membership and labels. Keep aliases as metadata. License subclass transitivity and membership propagation separately. An individual belonging to a class does not become a subclass. Prohibit converse membership, generic propagation of proximity or causes and unqualified part transitivity. Require the exact declared transitive property and scope. Evaluate disjointness only via scoped rules with explicit premises. Defer equivalence, existential restrictions and complex chains until the translation preserves their meaning. Never invent a named witness or infer disjointness from different labels.

For example, supplied dog ⊆ mammal and mammal ⊆ animal can justify dog ⊆ animal under a licensed rule. Preserve both premises and the rule. If an imported file already contains that consequence, check its origins before treating it as corroboration. Withdrawing the mammal edge must leave only independently warranted routes. These examples are external test expectations.

### Reusable scientific records

[D-009](DECISIONS.md#d-009--accumulate-verified-scientific-silver) places integrated scientific verification on the main development path. [E-011](EXPERIMENTS.md#e-011-reusable-scientific-silver) demonstrates one operational profile. The kernel continues to handle finite class claims in separate views. The [evidence compiler](../experiments/knowledge/science/adapters.py) and [admission rules](../experiments/knowledge/science/rules.py) supply the scientific interpretation. The [offline consumer](../src/scientific.py) uses only persisted evidence and operation-specific judgments for arithmetic.

| Record | Meaning and boundary |
| --- | --- |
| Source statement | One source digest, named subject, predicate and RDF object with its datatype or language. Keep blank-node context in the pinned document. Defer arbitrary restrictions. Source-local descriptions, labels, aliases, class and individual roles persist even when deprecated or unresolved. |
| Scientific concept | A stable identifier with release-specific testimony and role. Kinds, dimensions with exponents, prefix relations and units are scientific data. A unit may serve several kinds. The caller must choose a kind. Labels locate candidates only. |
| Scoped mapping | Subject, kind, matching dimension, reference unit, offset status, publisher factor, grounds and mapping version. A claim can remain unknown, unsupported, deprecated or contradicted while the source bytes and explanation survive. The reverse dependency index carries affected claims through reference and prefix changes. |
| Licensed operation | Require an exact positive scale warranted by compatible evidence and the current rule, kind and scope. Distinct grant identities include the actual dependencies. Evaluate the ratio of two approved scales in one dimension and reference. Preserve exactness without converting uncertainty into certainty. |

**Interpretive boundary.** SI reference roles follow the pinned SI base table and the [mapping policy](../experiments/knowledge/science/policy.json). Decimal multiplication uses explicit publisher links and an independent read of SI symbols and exponents. The mass path accounts for the prefix in the name of the SI reference. Reject alternative scales, vector mismatches, withdrawn support and obsolete inputs. A whitelisted external correspondence adds evidence requirements for the reviewed boundary. General definitions remain deferred. Dependencies sharing SI ancestry count as one origin. No new experimental mapping mutates the kernel’s axioms.

The manifest binds technical scope and policy version. Admission is local to the licensed operation. The [local lifecycle](KNOWLEDGE-OPERATIONS.md#scientific-replay) keeps event history and stale-answer protection outside the numerical operation. Gold evaluation, full ontology entailment, offsets, compounds and user measurement authorization remain open.

### Gold evaluation and reuse

Build a versioned view of evaluated knowledge with inspectable grounds. Gold can be wrong. Its purpose is to reuse warranted work while keeping every answer open to challenge. The proposed contract applies [A-000](AXIOMS.md#a-000--objective-reality-and-truth-seeking) and [D-003](DECISIONS.md#d-003--automated-learning-with-evidence-based-revision-protection).

| Distinction | What a response must disclose |
| --- | --- |
| Objective reality | What holds independently of anyone’s judgment. The system can be mistaken about it. |
| Evidence | What was reported, measured or checked and under what assumptions. |
| Accepted knowledge | Current provisional judgment in the specified view, including counterevidence. |
| Retrieved knowledge | Which prior judgment and justification remain applicable at this query revision. |
| Deduction | Which licensed rule follows from which warranted premises and conditions. |
| Deterministic computation | Operation, input types, values, version, precision and result. Reuse a validated addition operation to compute 1,283,456 + 9,187,321 = 10,470,777 without storing every sum. |
| Assumption | An explicit, inspectable premise. Keep any answer conditional on it. |
| Hypothesis | A candidate explanation with a proposed discriminating check. |
| Recommendation | Goal, justified applicability, alternatives, relevant constraints and consequences. See the [vehicle scenario](ACTIVE-KNOWLEDGE-ACQUISITION.md#vehicle-battery-evaluation). |

Require every factual conclusion to have grounds available before release. Deterministic replay can reproduce an erroneous definition, source, mapping, algorithm or rule. Avoid implicit assumptions. Report conflict, insufficient grounds and incomplete work distinctly. A retrieved answer inherits the original limits of its justification.

**Independence check.** If publisher X draws on observations A and B and publisher Y uses B and C, both depend on B. Two publication IDs cannot fill the protected pair. Preserve the input sets even when both sources normalize to one claim. The [E-003 controls](EXPERIMENTS.md#e-003-consensus-independence-test) handle declared overlap. Undisclosed copying defeated the threshold. Where independence is required and unverified, defer the bundle. A new audit identifying B must also reopen any cached judgments that relied on the apparent independence.

**Judgment boundary.** Retain separate support and opposition before excluding disputed premises. A completed evaluation can provisionally accept, reject by explicit opposition, suspend on conflict or remain unknown. If evaluation is incomplete, return the limiting check and missing work. An older explanation may be inspected at its own revision only.

**Reuse protocol.** Pin a baseline to release manifests, import closure, compiler and mapping versions, rule set, evaluation policy and checks. Index each route by its premises, origin sets, interpretation, scope, temporal bounds, grants, assumptions and relevant opposing search domain. Reuse it only after confirming those versions, applicability, eligibility, absence of intervening challenges and complete search coverage. Retain links to the underlying evidence. No proof may use its cached conclusion as its sole root.

**Change protocol.** A new opposing report may have no edge to an old proof. Track signed predicate, subject, time, unique slots and possible new rule matches as well as reverse dependencies. On correction, source merger, expiry, rule edit, new evidence or release change, suspend affected reuse and follow transitive dependencies. Recheck remaining alternatives, recompute both passes, publish one complete successor and keep the earlier baseline replayable. On exhaustion expose pending work. Reverse by a compensating revision with current checks. A withdrawn premise alone cannot prove the opposite. Require authorized changes to protected rules and strong empirical challenges while admitting legitimate counterevidence regardless of the submitter’s influence.

**Physical representation and access.** The [storage architecture](STORAGE-ARCHITECTURE.md) owns retrieval coverage, publication, candidate technologies and later workload comparisons. Keep [JSON Lines](https://jsonlines.org/) available for intermediate inspection and replay. The [read contract](STORAGE-ARCHITECTURE.md#read-optimization-contract) requires coverage of opposing evidence before issuing a settled judgment.

### Executed fragment

The first compiler preserves source-local RDF terms, including anonymous structures. Named classification requires unambiguous declarations at both ends in the same module. Keep object property identities, textual definitions, aliases, explicit individual typing and axioms available separately from rule authority. Unsupported inference remains deferred even where an entity has a supported declaration. A deferred restriction cannot become a generalized property fact. This view supports only explicitly supplied named edges and separately licensed subclass transitivity. An unresolved answer in this view makes no claim about complete OWL entailment.

The [BFO and RO comparison](E-007.md#e-007-initial-scientific-ingestion) found common named edges and divergent signatures. Keep one release interpretation per trial. Source assertions are recorded independently from the reports that carry them. A structural consequence returned from a publication remains dependent on that publication. An empirical challenge needs its own grounds and policy. Never count an embedded duplicate as an independent measurement.

## Occurs in review

See the [release-specific review](E-007.md#occurs-in-review) for the unresolved mapping and counterexamples.

### Reusable comparison contract

The [comparison tool](../experiments/e007/semantics.py) gathers incident arcs in subject, predicate and object positions and follows anonymous components in both directions. It compares local RDF structures modulo blank-node renaming, preserving list order. It partitions selected OWL/RDFS forms from notes, including labels and definitions. The second bucket also holds unclassified vocabulary. Its equality is an annotation check, never proof that unclassified material is harmless. Follow named dependencies separately. Counts describe triples, not distinct logical axioms.

| Outcome | Required justification and boundary |
| --- | --- |
| Matching structure | Isomorphic declared local axiom neighborhoods with a constraint beyond declaration. Report annotation differences separately. Broader theory alignment remains open. |
| Demonstrated equivalence | The isolated named inverse fragment differs only by orientation of inverseOf. The converse identity has the same meaning in either direction. |
| Conditional compatibility | For two isolated named domain guards A and B, a proposed positive pair can satisfy both if the subject is in their intersection. A model with one common member and one pair witnesses the local possibility. |
| Demonstrated incompatibility | Require that same positive pair and explicit disjointness of A and B. Its required subject would be in disjoint classes. Without a pair, the empty relation could still satisfy both. |
| Unresolved | Missing declarations, unfamiliar combinations, or divergent unproved structures. Expose both inputs and the missing basis. |

The proof examples are finite controls. The tool performs no general OWL consistency test. It cannot authorize a mapping even when a local check succeeds. [The bridge](../experiments/e007/bridge.py) continues to admit one module and named subclass reasoning only.

## E-007 initial ingestion and evaluation

See the [study design and scale gates](E-007.md#e-007-initial-ingestion-and-evaluation).

## Reusable computational relationships

For [M-03](DECISIONS.md#d-011--scientific-computational-relationships), distinguish a reported equation from permission to apply it. Record input roles, output quantity, evidence, dependencies and applicability. [E-013](EXPERIMENTS.md#e-013-optical-flat-calibration) tests this distinction for experimental scatter and propagated uncertainty.
