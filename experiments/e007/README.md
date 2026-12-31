# E-007 reproducible ingestion

Run from the repository root on Python 3.11+ with a POSIX filesystem supporting hard links. The CLI measures peak resident memory via the Unix resource module. The first fetch and dependency installation require network access.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r experiments/e007/requirements.txt
.venv/bin/python -B -m experiments.e007.build --fetch --out .e007/initial/silver.jsonl
.venv/bin/python -B -m unittest experiments.e007.test_pipeline -v
.venv/bin/python -B -m unittest discover -s tests -v
```

After acquisition, omit `--fetch` for strict offline use. Select fresh output names each time. The default performs normalization only. For a replay with explicit authority to evaluate the BFO named subclass projection, use these commands.

```sh
PYTHONHASHSEED=17 .venv/bin/python -B -m experiments.e007.build --out .e007/a/silver.jsonl --admit bfo --transitive
PYTHONHASHSEED=91 .venv/bin/python -B -m experiments.e007.build --out .e007/b/silver.jsonl --admit bfo --transitive
cmp .e007/a/silver.jsonl .e007/b/silver.jsonl
```

Add `--why CHILD_IRI PARENT_IRI` to a build with admission to see release-local triple witnesses and rules. Use full class IRIs from the selected module. Omit `--transitive` for the direct baseline. Use `--admit ro` in a separate view. The release controls require the default cache. Synthetic controls can run without acquisition via `python3 -B -m unittest experiments.e007.test_pipeline.Controls` in the dependency environment.

## Sources and rights

The [schema 1 manifest](manifest.json) is the exact release, full commit, retrieval URL, SHA-256, ontology/version IRI, license and import lock. Both tags were resolved to their commits and downloaded bytes compared to tagged Git blob IDs. Both RDF/XML ontology headers declare zero owl:imports. The modules can be acquired together. Their scientific interpretations must remain separate until reviewed.

- [BFO 2020](https://github.com/BFO-ontology/BFO-2020), [core release](https://github.com/BFO-ontology/BFO-2020/releases/tag/release-2024-01-29). Credit BFO 2020 authors and contributors as identified in the source, preserve credit and source links, include the [CC BY 4.0 license](https://creativecommons.org/licenses/by/4.0/) and indicate changes on sharing. The Silver transformation canonicalizes the RDF graph, annotates its coverage and projects named taxonomy. The bridge generates separate experimental deductions. Preserve these notices with any extract.
- [OBO Relation Ontology](https://github.com/oborel/obo-relations), [core release](https://github.com/oborel/obo-relations/releases/tag/v2026-09-04). RO contributors provide the core under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Credit retained for provenance. Assess any third-party material separately, including BFO-derived content. Never strip upstream terms on combination.
- [RO Core design](https://oborel.github.io/obo-relations/ro-core/) describes BFO reuse and divergence. Embedded content and isDefinedBy references differ from executable import directives. Release metadata and IRIs alone cannot certify equivalence.

## Reproducibility boundary

- **Bronze.** Review new pins before passing `--manifest`. Use immutable HTTPS commit URLs, lowercase SHA-256, explicit dependency IRIs, publisher credit and exact header values for this RDF/XML profile. List all modules in the manifest. Resolve each logical or version IRI to one local digest. Duplicate entries with identical descriptions do not create extra evidence. Unlisted imports, ambiguous bindings or header drift stop publication. Store external bytes read-only under `.e007/bronze` by digest with no overwrite. A local owner can still tamper with files. Every replay rechecks content. Keep the cache for offline use and delete a corrupt copy only after investigating it. File creation time is local operational metadata and does not establish observation time.
- **Silver.** [RDFLib](https://rdflib.readthedocs.io/en/stable/apidocs/rdflib.compare/) supplies RDF/XML parsing and canonical blank nodes in Python. [ROBOT](https://robot.obolibrary.org/extract) offers module extraction via OWL tooling for a later comparison. Its Java toolchain and possible changes to the module boundary add no necessary capability for these two complete files. No reasoner or Java installation required. Use reviewed inputs only. This loader limits bytes and parsed graph size and excludes DTDs. It is not a hostile-input sandbox.
- **Identity.** Each release row carries the manifest and resolved import edges. Each triple row retains subject, predicate and object as ordered RDFLib N3 terms, scoped to that release. Anonymous IDs are graph-local. Evidence IDs hash the tagged release and canonical terms. Assertion IDs hash the relation and exact ordered IRIs, so two publications may project the same content while keeping different evidence IDs. See [mapping policy](silver.py). Changes to canonicalization or the profile require replay and ID review. Bronze preserves original syntax, duplicate serializations and lexical forms that an RDF graph may normalize.
- **Accounting.** Supported declarations and named edges, metadata, deferred graph structures and quarantined ambiguities exhaust parsed RDF triples. The unit is a graph triple. A restriction can occupy many rows. Follow blank-node references within the release for the full expression. Keep aliases, language tags, definitions, property descriptions and incompatible constructs accessible. A comparison row reports only equality of label sets and selected outgoing structural triples including their anonymous subgraphs. It does not certify equivalence of imports, incoming axioms, annotations or entailments.
- **Admission.** The [adapter](bridge.py) consumes trusted in-memory records independently of JSONL. Each named parent supplies a predicate and the child is its typed subject. The trial grants the chosen release one provisional source role per explicit named subclass edge with a stable evidence ID. No independent corroboration, scientific protection promotion or truth status follows. The optional transitive rule is grounded over possible joins. Only the kernel can warrant an application. These rules are specific to the starting domain. Reground if a new edge expands it. No rule processes property assertions, individual membership, OWL inconsistency or an unstated temporal qualifier. A no-route result concerns only the scoped profile.

See the [experiment record](../../docs/EXPERIMENTS.md#e-007-initial-scientific-ingestion) for measurements and remaining controls.
