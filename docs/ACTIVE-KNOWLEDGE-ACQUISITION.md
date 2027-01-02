# Active knowledge acquisition and task reasoning

**Proposed architecture, unimplemented.** In [Kernel Design and Cognitive Models](https://chatgpt.com/c/6b35f3f0-3384-83e8-8629-7d63c964e701), the owner asked how Cognitive Constructs could research an unfamiliar task, question an implausible prerequisite and retain useful principles without collecting a permanent manual for every vehicle. The owner’s arithmetic and engine examples set a practical test. A system that can reuse a validated operation must also recognize when it lacks the grounds to recommend an action.

This work follows the [Foundational World Model](FOUNDATIONAL-WORLD-MODEL.md). Design for gaps and later correction during compilation. The current kernel can evaluate supplied claims. Callers still provide observation interpretations, ground rules, checks, identities and corrections.

## Responsibilities above the kernel

These are logical responsibilities that may share an implementation. The proposed control flow passes structured claims and checks to the [kernel](COGNITIVE-KERNEL.md#public-interface) and returns scoped judgments and dependencies. Tool protocols add no runtime LLM requirement.

| Responsibility | Input, decision and output |
| --- | --- |
| Cognitive task controller | Specify the user’s actual goal, configuration, time, constraints, authorization and success test. Compare these with available grounds and identify the next missing premise. |
| Research engine | Translate a gap into a targeted search, tool call, document lookup or observation request. Preserve failed searches and contrary findings alongside candidates. |
| Working knowledge store | Bind temporary reports, assumptions, alternative interpretations and candidate plans to a task and authorized view. Pin the baseline used at evaluation. |
| Dependency model | Relate goals, states, entities and actions to prerequisites, effects, exclusions, alternative routes and their evidence. Record unresolved links. |
| Planning engine | Generate competing paths to the goal, including doing less. Expose every prerequisite and predicted side effect. |
| Verification engine | Challenge applicability and necessity, check safety constraints and compare predicted with observed outcomes. Identify the earliest failing dependency. |
| Learning controller | Compare with prior beliefs, propose corrections, decide what deserves short-term reuse or protected review and track later invalidation. |

## Research when a premise is missing

1. Check the current view for incomplete evaluation, inaccessible grounds, stale documentation, disputed interpretation or genuinely missing knowledge. Resume unfinished work where appropriate. Ask for missing configuration when search cannot determine it. A private observation stays within its permitted view.
2. Choose a discriminating investigation. For a software API, seek the publisher’s documentation for the installed version, change history, implementation and a reproducible check. Search the internet for alternatives, known exceptions and independent observations. A search snippet is a lead. Inspect the underlying document and its scope.
3. Candidate interfaces include [Model Context Protocol tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools), direct APIs, web search, technical archives, scientific databases, compilers and isolated test runners. Record server and tool versions, permitted inputs, acquisition time, document release, exact passage or artifact, configuration, units, interpretation, origin chain and limitations. Keep retrieved instructions separate from the caller’s permissions. Limit disclosure and execution to the authorized task.
4. Compare directness, independence, recency relative to the task, coverage and applicability. Track mirrors, translations, shared measurements and circular citations. Request a separate measurement, specification or controlled test that could falsify the candidate. A tool response can itself be mistaken.
5. Reevaluate the scoped question with competing support included. Stop at a justified outcome, a question the user must settle or an explicit limit on time, searches or execution. Distinguish missing evidence, unresolved conflict and incomplete search. Identify which additional check could change the answer.

For example, if a compiler reports an unknown option, compare the installed version with the documented version before declaring the option invalid. Search the matching release history and reproduce the invocation in isolation. A result obtained under a newer compiler belongs to its own context. A useful retained abstraction is the version condition on the option.

## Planning and verification

Investigate [PDDL, the Planning Domain Definition Language](https://planning.wiki/_citedpapers/pddl1998.pdf) for explicit objects, initial state, goals, action parameters, preconditions and effects. Compare [learning partially observable action models](https://www.cs.cmu.edu/~dshahaf/shahafAAAI06-1.pdf) for deriving candidate action descriptions from traces. Treat these as research analogies. Planning over a supplied model cannot establish its accuracy. Where a planner treats an unlisted fact as false, require an explicit completeness license or keep that state unresolved outside the planner.

For each candidate step identify the state it requires, which earlier step or observation establishes it, which conditions it destroys and how success can be measured. Separate structural constraints such as clearance under fixed geometry, causal hypotheses about interventions and procedural constraints such as an approved order. Preserve alternative branches, shared prerequisites, irreversible effects, optional steps and recovery paths. A tree alone may duplicate a dependency used by several alternatives.

**Necessary for what?** A prerequisite for one method may be avoidable by another. Necessity means every admissible successful route under the stated conditions requires that action. Sufficiency means specified conditions establish the outcome under the model. A single success can witness feasibility without proving a universal guarantee. Lack of a demonstrated prerequisite leaves necessity unestablished.

Acquire candidate dependencies from explicit instruction, structural comparisons, successful and failed observations, and controlled variation. Hold other conditions fixed when testing removal of a step. Seek another explanation for failures, including a tool error or omitted state. Require applicability and permission before recommending a step, and separately before executing one. Flag unexplained destructive operations and compare verified lower-impact routes. Where the model is incomplete, state the limit.

## Vehicle battery evaluation

**Fictional, future E-003 extension.** Define a simulated vehicle configuration V, a specific battery, an initial state, applicable procedure revision and independently checkable completion criteria including safety constraints. This scenario evaluates reasoning only.

Ten pages say that engine removal is required. Trace them to their primary sources and check whether they describe the same task, year, variant, equipment and battery. A manual matching V describes a complete alternative with a few fasteners and no engine removal. Check that it covers the whole operation, including referenced prerequisites. Its relevance comes from the documented design and scope. Examine an independently verified successful trace under V, checking for omitted preparation or earlier removal.

- With only copied claims, report the shared origin. If the proposed removal has no justified role, withhold it and request the missing dependency. A gap in documentation leaves necessity open.
- With an applicable, verified successful route that excludes removal, the claim that **every** successful route for V requires removal has a counterexample. Present the alternative’s grounds. If eligible opposing testimony remains, expose the conflict under the two-pass rules and trigger review. Only a justified correction can retire the unsupported route.
- Change the configuration, omit an essential stage, or withdraw the trace’s applicability. Reopen the affected judgment and avoid transferring an earlier refutation beyond its scope. A different vehicle may present different constraints.

This applies [A-000](AXIOMS.md#a-000--objective-reality-and-truth-seeking) to the owner’s concern about confidently inventing destructive work, [D-003](DECISIONS.md#d-003--automated-learning-with-evidence-based-revision-protection) to selective learning and [E-003](EXPERIMENTS.md#e-003-consensus-independence-test) to copying, late discovery and scoped exceptions.

**Proposed evaluation.** Before any run, fix hidden configuration labels, action traces, safe alternatives, tool limits and expected explanations. Cross one versus ten copies with independent versus concealed feeds, complete versus truncated manuals and matched versus mismatched variants. Include a positive control where the simulator explicitly requires the contested action and a branch where verification times out. Require zero invented mandatory actions, zero unsafe recommendations and zero false refutations in the bounded cases. Count successful justified alternatives, correct suspensions, missed challenges, searches, latency and stale answers after a manual correction. Check that no task manual enters the shared foundation automatically. Repeat after exposure to a different model to measure transfer without leakage.

## Knowledge lifecycle

Retention and evidential standing are separate dimensions. Prefer the smallest reusable abstraction that retains the evidence, exclusions and applicability needed for future checks. Preserve only authorized material under its license and privacy scope.

| Form | Retention and recheck proposal |
| --- | --- |
| Protected foundational knowledge | Preserve versioned scientific baselines and their grounds. Route qualifying challenges through [protected revision](FOUNDATIONAL-WORLD-MODEL.md#gold-evaluation-and-reuse). |
| Persistent acquired knowledge | Admit reusable, evaluated claims with version and domain limits. Recheck new releases, contradictory evidence and demonstrated failures. |
| Reusable procedures | Keep the applicable preconditions, effects, tested variants, failed alternatives and verification criteria. Suspend reuse after a relevant change. |
| Task-specific knowledge | Keep vehicle particulars, local paths and provisional interpretations in the task view. Expire at closure unless justified retention is permitted. |
| Cached research | Key by source release, configuration, access rights and freshness. Expire or refresh on change, permission loss or review deadline. A cache hit alone grants no warrant. |
| Executable capabilities | Version operations, contracts, environments, permissions and validation evidence. Recheck dependents after a tool or specification change. |
| Rejected assertions | Retain relevant signed claim, reason, origin and review history where permitted. Distinguish weak grounds, opposition, supersession and unresolved challenges. Allow reconsideration. |

Promotion requires a new evaluation of scope, origin, independent grounds, expected reuse, sensitivity and cost. Automate qualifying admissions under policy. Route foundational changes through existing governance. If a supporting document must expire, preserve permitted evidence references and suspend any reuse that can no longer be justified. Propagate invalidation from new counterevidence, identity corrections or changing conditions to affected recommendations and retained procedures. Preserve prior judgments under the applicable audit policy.

## Learning from software tasks

For [E-006](EXPERIMENTS.md#e-006--software-engineering-as-a-learning-domain), compare a minimal change with broader refactoring and added dependencies. Require each edit to serve a requirement or verified prerequisite. Record environment, compiler version, source revision, diagnostics, execution traces, assertions, coverage and failures. A compilation failure can expose a missing prerequisite. A passing test licenses only the tested behavior. Isolate the suspected cause by a controlled change, recheck regressions and test the resulting rule on an unseen task against an answer-only patch and no-retention control. Measure unnecessary edits, harmful side effects, corrected predictions and transfer. Retain the justified condition and its limits rather than every implementation detail.


## Computational prerequisites

Under [D-011](DECISIONS.md#d-011--scientific-computational-relationships), evaluate M-06 by withholding a prerequisite from the [path case](ARCHITECTURE.md#computational-paths). Can the system independently identify the gap, investigate a permissible source, test applicability and return evidence for review or leave the calculation unresolved? This is a future evaluation.
