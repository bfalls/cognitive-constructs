# Foundational World Model

**Authoritative working specification, proposed design.** The owner endorsed investigating inherited scientific knowledge and staging acquisition and compilation. [D-005](DECISIONS.md#d-005--foundational-world-model-research) records the boundary. The first E-007 trial evaluated two small scientific modules. No standing baseline has been published. See [E-007](#e-007-initial-ingestion-and-evaluation) for the remaining gates.

**Research provenance.** [Kernel Design and Cognitive Models](https://chatgpt.com/c/6b35f3f0-3384-83e8-8629-7d63c964e701), from “1. Proposed Foundational World Model architecture” through the closing handoff. The owner asked how to optimize a large collection without spending hours rechecking arithmetic or silently inventing a step in a repair. That motivates separate tests of semantic fidelity, justified reuse and retrieval coverage. The [task specification](ACTIVE-KNOWLEDGE-ACQUISITION.md) owns on-demand research and retention.

## What belongs in a baseline

The Foundational World Model supplies inherited concepts and evaluated domain knowledge. The [kernel](COGNITIVE-KERNEL.md#first-executable-slice) supplies evaluation and revision procedures. Keep the scientific content replaceable independently of the mechanisms. Keep personal reports, task hypotheses and core commitments separately scoped.

Distinguish a proof relative to axioms, an exact definition such as a metre expressed in centimetres, a revisable empirical classification, and a model prediction conditional on pressure, composition and measurement regime. A measurement expressed in exact units can still be uncertain. A water phase claim needs conditions. A formal consistency check cannot establish empirical accuracy.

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

Preserve original bytes per release, a publisher and artifact ID, acquisition URL and instant, upstream version, checksum and algorithm, license and attribution, format, dependency pins, superseded release and acquisition failures. Verify independently published checksums when available. Record locally calculated digests as replay controls. Resolve imports to pinned artifacts and flag gaps. Never replace an earlier release in place. Prefer external artifact storage with small permitted fixtures, manifests, mappings and build recipes tracked locally. Block publication on unresolved distribution rights or missing essential imports.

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

The [BFO and RO comparison](EXPERIMENTS.md#e-007-initial-scientific-ingestion) found common named edges and divergent signatures. Keep one release interpretation per trial. Source assertions are recorded independently from the reports that carry them. A structural consequence returned from a publication remains dependent on that publication. An empirical challenge needs its own grounds and policy. Never count an embedded duplicate as an independent measurement.

## Occurs in review

**Q-015, local verdict: unresolved.** The two [pinned modules](../experiments/e007/manifest.json) describe a similar event-to-setting relation. Their direct axioms differ. Keep both meanings local to their own interpretation. No property mapping is licensed. The [review controls](EXPERIMENTS.md#e-007-source-comparison-and-inspection) and [inspector](../experiments/inspector/README.md) let a reviewer reproduce this comparison. The following abbreviations use the BFO namespace unless prefixed otherwise.

### Roles, expressions and scope

| Check for 0000066 | BFO Core | RO Core |
| --- | --- | --- |
| Forward direction | The occurrence is the first argument, its setting the second. | Same argument order. |
| Object property domain | Process (0000015) **or** process boundary (0000035). An anonymous union. | Occurrent (0000003). |
| Range | Site (0000029) **or** material entity (0000040). A second union. | Independent continuant (0000004). |
| Inverse declaration | 0000066 inverseOf 0000183. The latter has explicit reversed unions as domain and range. No 0000067 declaration here. | 0000066 inverseOf 0000067. No directly asserted domain or range on 0000067. The inverse axiom gives the reversed typing for a pair. No 0000183 declaration here. |
| Property composition | No property chain for this role in the pinned module. | Two ordered inclusions using part of (0000050), described below. |
| Text | SKOS definition and examples. 0000183 “environs” also has a process-containment alias and its definition reverses the arguments. | IAO definition and explanatory comment. 0000067 “contains process” carries the inverse's copied forward wording with a comment identifying the converse perspective. |

Under [OWL direct semantics](https://www.w3.org/TR/owl2-direct-semantics/), an asserted pair implies domain and range membership. These are necessary consequences. Given suitably typed arguments alone, neither graph forces that pair. Union membership does not choose a particular disjunct. Absence of a type in one core leaves room for additional typing.

**Dependency check.** Both BFO disjuncts on the left lie under occurrent. A site lies under immaterial entity (0000141), in turn under independent continuant. Material entity also lies under independent continuant. Thus the BFO typing implies the broader RO typing given the BFO hierarchy. The reverse inclusions have no corresponding proof here. A temporal region is an occurrent, yet its classification alone supplies no license for occurrence in a setting. Likewise an arbitrary independent continuant need not have been established to be a site or material entity. The broader RO signature alone cannot establish an actual extension strictly larger than BFO’s.

The incoming inverse statements at 0000183 and 0000067 matter even though their subjects are 0000066. If both modules were aligned on exactly the same forward extension, both inverse extensions would have to be its converse. Different inverse names can denote that same converse. The assumption of one aligned forward extension is precisely what needs investigation. Different inverse names prove no contradiction. The shared forward name supplies no cross-release proof.

**Chains and incoming uses.** In the pinned RO graph, 0000066 occurs twice as a list member as well as the head of both chains. Following incoming rdf:first back through rdf:rest recovers the owners. For P = occurs in and L = part of, the ordered implications are:

- L(x,y) and P(y,z) imply P(x,z). A part of the occurrence inherits its setting.
- P(x,y) and L(y,z) imply P(x,z). The occurrence inherits a larger setting.

Neither licenses P composed with itself. The chains also propagate the RO typing constraints to the newly introduced endpoints. RO declares 0000050 transitive with inverse 0000051 and supplies contextual annotation RO_0001900 → RO_0001901. Compare its subproperties and anonymous restrictions on that relation. These references do not supply observation times for a particular pair. BFO Core has no matching 0000050 declaration. BFO’s continuant parthood and occurrent parthood cannot silently replace this single role. Check subtypes, time overlap and disjoint continuant/occurrent categories before considering transfer. For example, if a continuant were erroneously supplied as a part of the occurrence in the first chain, the result would type it as an occurrent as well. This is a proposed adversarial input. No such empirical case was observed. Neither module supplied another incoming named axiom on 0000066 in this scan. There is no automatic reverse chain or mapping.

### Language, time and space

BFO’s definition describes a process or boundary occupying a spatiotemporal region. At every time it exists the setting must exist and the projected spatial extent must be part of the setting’s occupied region at that time. RO’s definition speaks of a process, material or immaterial setting, temporal coexistence and **proper** containment of the projection. Its paraphrase emphasizes an independent continuant. RO’s range formally says independent continuant. Its textual narrowing to process does not appear as a process-only domain axiom. Similarly the inverse copied text does not reverse the formal roles a second time.

“Occurs in” and “contains process” can express different viewpoints on one ordered observation. The critical differences concern quantification and scope. Boundary versus process, a site versus arbitrary immaterial entity, and proper inclusion versus possible equality need separate tests. Neither binary OWL declaration enforces the full time-indexed prose. Spatial coincidence at one instant cannot settle an all-instants condition. Jointly considering an event and a setting type does not establish actual occupation. No temporal facts, spatial tests or new sufficient conditions entered the classifier.

### Mapping gate

A restricted interchange hypothesis would require a process and material setting identified in both views, agreed existence and projection over every relevant time, strict containment, aligned inverse roles, and validation of all applicable part paths under the same interpretation. Different times or missing measurements defeat that check. Test a boundary, a non-site immaterial setting, equality at the boundary, loss of containment at one time and a whole whose parts change. Compare both directions, their dependent classifications and incoming chains. A common example would establish a case of overlap only. To approve a general bridge require independently reviewed implication evidence in both directions over the intended scope, preserved constraints and explicit exceptions. Keep any transformation release-specific and reversible. [Q-015](OPEN-QUESTIONS.md#q-015--ontology-boundaries) stays open.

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

**Initial bounded run completed.** The [observations](EXPERIMENTS.md#e-007-initial-scientific-ingestion) and [replay controls](../experiments/e007/README.md) cover the two core releases and finite classification. The broader study below retains its prospective controls. The initial run stops before Gold.

**Hypothesis:** a small real scientific module can be compiled reproducibly into the kernel’s finite fragment with every omission visible. Maintain the existing regression suite. Keep curated expectations outside learner input.

1. **Source gate.** Select one coherent BFO and RO release pair, check rights and pin imports. Choose about 100 concepts (expand toward 300 if needed). Freeze a manifest and a hand-reviewed list of source axioms, deliberately unsupported constructs and expected consequences before execution.
2. **Compile.** Run two clean Bronze-to-Silver builds. Require identical canonical IDs and normalized content excluding acquisition timestamps, a source location for every imported assertion and zero silent omissions. Inject a broken import, duplicate alias and unsupported restriction. Expect explicit quarantine or deferment and no fabricated inference.
3. **Bridge.** Supply an explicit mapping to current typed subjects and integer roles, one compatible context per view, eligible reports and finite ground rules. Preserve the reverse mapping to source IDs. Reject ambiguous interpretations. Compare direct retrieval with held-out multi-hop questions and reverse-direction traps. Add a separately sourced domain module for dog classification, chemical identity and unit examples as needed. Neither BFO nor RO alone supplies the full test world.
4. **Challenge and revise.** Test animal membership without illicit reversal, water state with missing conditions, molecule versus organism without invented disjointness, metre to centimetre conversion with incompatible units as control, and a copied import versus independent grounds. Challenge a protected claim with unsupported pressure, then eligible opposition. Withdraw a shared premise and restore an independent alternative. Require expected signed judgments, grounded explanations and unchanged unrelated facts at each revision.
5. **Compare Gold.** Persist and reload the candidate snapshot. Compare full rebuilding with indexed retrieval and proof reuse. Hide a contrary route outside the first retrieval page, exhaust a budget and change a dependency after caching. Require zero unsupported settled answers, zero missed applicable counterclaims, identical completed judgments and matching explanation dependencies. Record incomplete cases separately.

Proposed scale gates after the initial 100-concept check are 1,000 for cross-domain transfer, 10,000 for indexing, 100,000 for revision and 1,000,000 for scalability. At each gate record artifact and rule counts, supported coverage, negative cases, query latency, peak memory, inspections, work, invalidated routes and replay differences. Stop on semantic divergence. Predeclare hardware and limits in the [register](EXPERIMENTS.md#execution-records) before running. No scale target is a measured capacity.

