# Choose a check and interpret its result

Start with the user-visible outcome and the smallest example that distinguishes it from a plausible wrong answer. For release-wide checks, use the project’s existing gate path.

## Code quality

**Self-documenting code.** Use descriptive names, predicate booleans, focused
functions, and plain control flow. Write for the next maintainer. Comment only
on non-obvious intent or gotchas; never restate the code.

**Shared rules and state ownership.** When several callers implement the same domain decision, ask what would happen if the proposed shared module were deleted. Would complexity disappear or spread back to its callers? Keep the rule and its valid transitions together when callers would otherwise have to reconstruct them. For example, a screen and a background job can use the same pure eligibility decision while each handles its own inputs and effects. Similar-looking flows with different eligibility rules can evolve separately.

## Testing

**Choose the failure boundary.** Exercise the smallest real boundary that can distinguish the intended result from the plausible wrong one. Drive browser behavior through the browser. Exercise persistence against the database with independently chosen records. Use hand-calculated examples for money and pure transforms. Keep a known failing example when fixing a regression.

**Give each user-visible failure one primary test.** Add a second path when it can catch a distinct failure, and name that failure in the test. For example, a return test can verify that importing three units and returning one preserves the other two. A refund test can verify that the credited amount reaches the right account. Exercise the shared credit-linking interaction once. When consolidating a suite, compare repeated work and gate time across several comparable runs, and keep failures specific enough to diagnose.

**Every new route gets a test.** Ship the test in the same commit as the
route. Untested routes reach production broken.

**Prove the test bites.** For a fix or a security rule, revert the fix, watch
the test go red, restore. A test that can't fail in the configuration it runs
in protects nothing.

**Test what users run.** If the project ships templates, defaults or a
one-click config, the suite runs that configuration too, not only yours.

**Isolated, comparable runs.** Isolate mutable state for each run. A CLI test can use a temporary directory. A database test can use a disposable database.
Seed deterministic stubs from fixture identity, not run/job IDs, so
comparisons don't produce false regressions. Reuse a server or build only after
verifying it's the one you intend to test.

## Model checking with EveryState

EveryState is an option when correctness depends on the order of events. Write down one promise the user relies on. Model the smallest set of actions that can challenge it in TLA+, splitting steps wherever another operation can intervene. Treat a step as atomic only when the implementation enforces that boundary. Use a small finite set of actors and inputs, and include delays, retries or lost replies when relevant. [EveryState and its formal verification skill](https://github.com/mattzcarey/everystate/tree/main/skills/formal-verification)

Run the checker against the invariant, then map each step of a counterexample back to the source. For a fix, keep a configuration that exposes the original failure and another that checks the corrected behavior. Record the checker version, command, bounds and assumptions beside the model. Exercise the failing event order through the real interface as well. A passing exhaustive run covers the reachable states of that model within those bounds.

## Keep verification repeatable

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
