# Choose a check and interpret its result

**What could break, and who would notice?** Find the cheapest existing check that would catch that failure. Add a permanent test only when it protects a distinct behavior worth maintaining. Keep the project's required merge and release checks.

## Code quality

**Self-documenting code.** Use descriptive names, predicate booleans, focused
functions, and plain control flow. Write for the next maintainer. Comment only
on non-obvious intent or gotchas; never restate the code.

**Shared rules and state ownership.** When several callers implement the same domain decision, ask what would happen if the proposed shared module were deleted. Would complexity disappear or spread back to its callers? Keep the rule and its valid transitions together when callers would otherwise have to reconstruct them. For example, a screen and a background job can use the same pure eligibility decision while each handles its own inputs and effects. Similar-looking flows with different eligibility rules can evolve separately.

## Testing

### Decide whether to add a test

| What changed | First check | When to add lasting coverage |
| --- | --- | --- |
| Spacing, colors, markup or ordinary copy | Inspect the affected states at relevant sizes and try the nearby action. | Usually no new test. A specific regression such as a toolbar covering the download action may earn a focused interaction check. |
| Internal refactor | Run existing checks through the public entry point. | Characterize an uncovered behavior at risk before moving it. Drop temporary probes once the change is verified. |
| New or changed behavior | Extend the closest example that would catch a wrong outcome. | Add a case when an existing check could pass while the requirement fails. |
| Bug fix | Reproduce the failure on the old behavior. | Keep the smallest regression that fails before the fix and passes afterward. Reuse a fixture or add a row to an existing test when that isolates the failure. |
| New route or public operation | Exercise the shipped entry point, including any new authorization boundary. | Cover its distinct contract in the same change. An existing journey or a row in a route table can cover it. |

**Give each failure one primary test.** A second layer should catch a different mistake. A download rule can select the correct originals while the archive writer drops a file. Test the rule's edge cases once and inspect one real archive through the writer. Repeat the full setup only where the setup is part of the risk. [Testing behaviors](https://testing.googleblog.com/2014/04/testing-on-toilet-test-behaviors-not.html)

### Choose the smallest useful boundary

Choose unit tests by the rule they protect. A selection limit may deserve examples just below, at and above the limit. A component that forwards the selection usually needs no unit test of its own. Avoid quotas for test counts or proportions.

| What could go wrong | Where to check it |
| --- | --- |
| Selection limits, expiry at the deadline, rounding or parser edge cases | A focused unit or property test of the rule's public inputs and outputs. Use independently chosen examples and a controlled clock. |
| A failed save leaves no way to retry | Drive the component through failure and recovery with a controlled dependency. Check the outcome a user can observe. |
| A selection disappears on reload or the wrong tenant can fetch an original | Exercise the real persistence or authorization boundary with independent records. Verify the stored result or denied access directly. |
| A keyboard user cannot reach Download, or a click produces the wrong file | Use a real browser for the interaction and inspect the resulting download. Keep setup direct and deterministic. |

Skip one-test-per-function scaffolding, private variable assertions, trivial forwarding tests and mocks that prescribe a sequence of helper calls. A value, count or order can matter when it crosses a boundary. Examples include a published API field, the exact images delivered, or a single charge after a retry. Check that observable effect.

### Keep UI changes local

Treat HTML classes, CSS pixel values, DOM nesting, private state and ordinary wording as changeable. Avoid copying them into assertions, selectors or full-page snapshots. Reading a source file to check for a class, variable or string cannot show whether a control works. Test the action and its consequence. For a gallery, select two photos, deselect one and verify that only the remaining original is delivered. [Browser examples and exceptions](../profiles/web-services.md#choose-what-a-browser-test-observes)

Reserve exact comparisons for explicit requirements. A legally approved sentence, a promised export dimension or a public error code can warrant one focused check. Cite the requirement and keep that assertion out of unrelated journeys. Use rendered previews for routine design review.

### Prune a brittle suite

1. Start with the tests that failed together on a harmless change. For each one, name the distinct bug that would escape if you deleted it. Identify the checks already protecting that outcome.
2. Keep the cheapest reliable check for each risk. Move repeated setup into fixtures, replace private assertions with observable outcomes and remove redundant cases. Preserve independent checks for accessibility, authorization, persistence and actual delivery where those can fail separately.
3. Check the replacement with two isolated edits. A harmless rename, rewording or restyle should leave behavior tests green. A plausible bug such as packaging every photo should turn the relevant test red. Restore both edits and rerun. If both pass, strengthen the outcome check. If both fail, look for incidental coupling.
4. Review what protection remains under [standards governance](#standards-governance). Record removed or merged cases and any real gap. A bulk snapshot refresh, skips or weaker expectations cannot establish equivalent coverage.

### Keep the edit loop short

Document the fastest command for a single affected check beside the full gate. While editing, run that check or the smallest relevant group. Seed unrelated prerequisites directly, use controlled completions instead of sleeps and reuse expensive setup where isolation allows it. Broaden the run when shared navigation, styles, storage or service boundaries change. Run the full required suite at its existing gate.

Apply [fewer and faster](profiling.md#fewer-and-faster) to the work behind a test run. Count builds, browser launches and fixture resets per edit and time each step. If several checks rebuild the same unchanged artifact, build it once and share it while keeping each test's mutable state isolated. Measure again before tuning individual tests. The [Effect UI example](effect-ui-testing.md#measure-the-feedback-loop) saved more time by moving visual review out of routine edits than by reducing the number of checks.

When improving a suite, measure **authoring, maintenance and run time**. Track time to add a representative behavior check. For a cosmetic edit, count unrelated failures, files and baselines needing edits, and time spent repairing them. Compare median time to a result across several runs on the same machine. Confirm the same deliberately broken behavior still fails.

## Model checking with EveryState

EveryState is an option when correctness depends on the order of events. Write down one promise the user relies on. Model the smallest set of actions that can challenge it in TLA+, splitting steps wherever another operation can intervene. Treat a step as atomic only when the implementation enforces that boundary. Use a small finite set of actors and inputs, and include delays, retries or lost replies when relevant. [EveryState and its formal verification skill](https://github.com/mattzcarey/everystate/tree/main/skills/formal-verification)

Run the checker against the invariant, then map each step of a counterexample back to the source. For a fix, keep a configuration that exposes the original failure and another that checks the corrected behavior. Record the checker version, command, bounds and assumptions beside the model. Exercise the failing event order through the real interface as well. A passing exhaustive run covers the reachable states of that model within those bounds.

## Keep verification repeatable

For a fix or a security rule, demonstrate that the check catches the original failure in an isolated environment. Restore the intended behavior and rerun. Exercise shipped templates, defaults and one-click configuration when they affect the promise.

Isolate mutable state with a temporary directory, disposable database or per-test records. Seed deterministic stubs from fixture identity so comparisons survive new run IDs. Verify the identity of any server or build you reuse.

Parallelize independent checks after isolating their files, data and other mutable inputs. Reuse a result only when its relevant source, configuration, dependencies, toolchain and environment still match. A Markdown file embedded in a binary is a build input. After shipping, run a short check through the installed or deployed artifact. Hosted applications can use the [web service checks](../profiles/web-services.md).

## Quality and verification

**Three kinds of standards.** Use the project’s native checkers for deterministic source rules. Test
harnesses verify behavioral contracts against the real implementation. Review
owns design and risk decisions. Agent skills help prepare work and evidence;
an agent's judgment is never a substitute for a deterministic merge gate or
the reviewer responsible for an exception.

**Independent expectations.** Establish the requirement, invariant or reference
before implementing the feature. Tests generated alongside code can repeat
its mistake. Expected values come from a spec, hand calculation or independent
reference. A round trip needs an independent example when two matching bugs
could cancel each other.

**Property testing where it earns its keep.** Use the project's property-testing library for parsers, algorithms, cryptographic and
money calculations that E2E cannot explore adequately. Exercise valid and
hostile inputs, boundaries, ordering and scale. Keep minimized counterexamples
and rerunnable commands. Never narrow a failing generator or loosen an oracle
to obtain a pass without an independently justified correction to the test.

**Evidence belongs to the decision it supports.** For a local regression check, identify the failing example, command and observed outcome before and after the fix. When a merge or release will trust a prior run, retain the report the checker produced, the command, relevant input identities, outcome and actual coverage. Account for skips, retries, timeouts and reporter limitations. Missing, stale or unreadable evidence leaves coverage unknown. A required gate with unknown coverage blocks until it is verified.

**Formal verification.** Use machine-checked proofs selectively for
high-consequence logic with explicit, stable requirements. Keep approved intent
in `docs/` and link proofs to it. State the properties, assumptions, and
implementation covered. A proof of a separate model must explain its connection
to production code; it does not automatically verify that code.

For a finite decision table, generate the proof input from the table the application actually uses and check regeneration for drift. Derive the theorem from an independent requirement. For example, a routing table may cover every status yet still send a closed case back to the work queue. Keep a runtime check for any decoding or dispatch behavior outside the proof.

**Proof integrity.** AI may propose specifications and proofs, but must not
silently change requirements, weaken claims, or add assumptions to make checks
pass. For Lean, check the expected theorems and their dependencies, reject
incomplete proofs, and review additional trust assumptions. Apply the same
source-bound evidence and change-review rules as other gates.

## Risk profiles

**Authorization.** Test anonymous, owner, other-owner/tenant and read-only
actors against the resource and action matrix. Denied operations must leave
state unchanged. Server enforcement is the contract; UI visibility is secondary.

**Resilience.** Test response loss after commit, replay with the same operation
identity, concurrent claims and opposing requests. Assert entities, counters
and history, not just status codes. Use isolated state and staging-specific
identifiers for resets.

**Performance.** Budgets name the statistic, unit, workload, environment and
minimum sample count. Gzip budgets cover transfer size; measure actual latency,
CPU, memory and request counts where they matter. Cap test resource use and
justify threshold changes with comparable evidence.

**Dependencies.** Review direct/transitive changes and newly allowed install
scripts, and retain known-vulnerability audit results. Unavailable advisory
services do not produce a clean scan. A clean result covers the inventory and
advisory source used, not every possible supply-chain risk.

## Standards governance

**Review the definition of passing.** Compare budgets, baselines, gates, assertions, exclusions and enforcement with the review base. A passing run under weaker rules does
not approve the weakening. The reviewer records why it is appropriate and what
protection remains.

**Metrics need context.** LOC and comment-ratio ceilings are explicit choices,
not universal quality requirements. Preserve existing project policy until a
reviewed migration. Legitimate feature growth can increase code size. Keep
names and structure readable rather than optimizing syntax for a score.
Detailed source rationale stays in `docs/`. Review narrowly scoped required
legal notices or machine directives separately from prose comments.

**Accountable debt.** Temporary waivers name an owner, exact finding, reason
and expiration. Permanent intentional growth is an explicit budget decision.
Baseline updates explain the measured increase in the same change. Ordinary
checks and previews never create approval, update a baseline or change rules.

## GitHub projects

**Git.** Initialize new repositories with `git init -b master`. Check an existing repository’s default branch before creating a worktree or choosing a pull-request base. The GitHub API (`gh api` / REST) is the
primary path: some agents never clone, so commits, branches and PRs must work
without a checkout. Use local git when a checkout already exists. Commit and
push completed work after verification. Branch for large changes. Commit messages describe the
change only: no model attribution, no "Co-authored-by", no AI mentions.

## Locate the enforcement point

Trace the normal commit, CI or release command into the scripts it actually invokes. Record the command, covered inputs, blocking exit condition and where to find its result. An installed tool or named build target establishes availability. A required job or release path establishes enforcement on that path. Use the actual review base when comparing changes to the definition of passing.
