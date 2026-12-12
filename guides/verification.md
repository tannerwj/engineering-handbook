# Choose a check and interpret its result

Start with an expected result you can establish independently of the change. A requirement, hand calculation or known example can catch a mistake that the implementation and its new test share. A round trip alone can hide two matching bugs.

## Find the first wrong result

1. **Reproduce the symptom.** Use the affected entry point, version, inputs and configuration. Keep a similar case that works. For an intermittent failure, capture the event order or control when each operation finishes.
2. **Follow the difference.** Compare what enters and leaves each relevant step. For a missing row in a download, inspect the stored record, query result and downloaded file. If the query already omitted the row, editing the serializer cannot recover it.
3. **Test the explanation.** Predict what else would fail if the suspected cause were true. Vary that one condition. If the prediction fails, revise the explanation before making another change.
4. **Verify the repair.** Run the regression on the original behavior and confirm it fails for the expected reason. Use an isolated copy if you need the old version. Run the same check on the fix and verify the neighboring case still works.

If you cannot reproduce the failure, report what you tried and the missing observation that would distinguish the remaining explanations. Label any unconfirmed diagnosis.

For a refactor, capture supported behavior first. Compare the same inputs before and after, including failures and side effects. If you uncover a possible bug, [check the intended behavior](intent.md) before folding a behavior change into the refactor.

## Testing

Choose the smallest check that can expose the mistake.

| What could go wrong? | Where to check |
| --- | --- |
| A formula rounds at the wrong step | Use hand-calculated inputs where the two rounding orders disagree. |
| A save updates only memory | Exit, reopen through the application and check the saved records. |
| A handler works but the route is missing | Exercise the registered route through the server. Cover each new route in the change that adds it. |
| A form shows success before the write completes | Hold the response in a browser test, then fail it and check recovery. |
| A package works only in the source checkout | Install the shipped artifact in a clean consumer with its published defaults. |

Give each failure a primary test. Add another path when it catches a distinct mistake. For example, a return test can check the remaining quantity while a refund test checks the credited account. When consolidating a suite, compare the failures it catches and the time it takes across comparable runs.

## Keep verification repeatable

Isolate mutable state with a fresh directory, database or tenant. Seed stubs from fixture identity. Parallelize independent checks once their writes are isolated. Verify which server or build is under test.

Reuse a result only when its relevant source, dependencies, configuration, toolchain and environment still match. Include embedded inputs such as Markdown bundled into a binary. After release, exercise the installed or deployed artifact. See [hosted web services](../profiles/web-services.md) for staging and smoke checks.

## Risk profiles

| Risk | Evidence |
| --- | --- |
| [Authorization](security.md) | Try the owner, another tenant, a read-only actor and an anonymous caller where relevant. Check the server decision and verify denied writes leave business data unchanged. |
| [Resilience](provider-sync.md) | Lose a reply after commit, replay the same operation and overlap competing claims. Inspect entities, counters and history. |
| [Performance](profiling.md) | Name the workload, environment, statistic, unit and sample count. Bound test resource use. A smaller transfer alone leaves latency and CPU unmeasured. |
| Dependencies | Review direct and transitive changes and newly allowed install scripts. Record the inventory and advisory source scanned. An unavailable service leaves the scan incomplete. |

## Quality and verification

Use native checkers for deterministic source rules, executable tests for behavior and accountable review for design decisions and exceptions. A model can prepare evidence. The project's required gates and reviewers still decide whether the change can ship.

### Locate the enforcement point

Trace the normal commit, CI or release command into the scripts it invokes. Identify the covered inputs, blocking exit condition and result. An installed checker may never run. A job may run and still allow failure.

### Standards governance

**Check what passed.** For a local fix, report the failing example, command and before/after result. For a merge or release that relies on a prior run, retain the original report, input identities, command, outcome and coverage. Account for skips, retries, timeouts and reporter limits. Missing, stale or unreadable evidence leaves a required gate unresolved and blocks that decision.

**Review the definition of passing.** Compare assertions, generated inputs, exclusions, budgets, baselines and enforcement with the actual review base. If a test is wrong, show the independent requirement that justifies correcting it. A passing run under a weaker rule still needs review of the lost protection.

**Handle growth explicitly.** Keep existing project budgets until a reviewed change. Explain measured growth and why it is justified. Preserve readable names and required notices. Temporary waivers need an owner, finding, reason and expiration. Ordinary checks and previews leave rules and baselines untouched.

### Code quality

Use descriptive names and plain control flow. Explain non-obvious constraints where a maintainer could accidentally break them. To check whether a shared module earns its place, imagine deleting it. Would several callers have to reconstruct the same decision? A screen and a background job can share an eligibility rule while each handles its own inputs and effects. Similar-looking flows with different rules can evolve separately.

### Property tests and proofs

**Property tests** help when examples cover little of a parser or algorithm's input space. Exercise boundaries, ordering, scale and invalid inputs. Retain minimized failures and rerunnable commands. Review changes to generators and expected results as carefully as changes to the implementation.

**Machine-checked proofs** suit high-consequence logic with stable requirements. Derive the claim from approved intent. Identify assumptions, dependencies and the implementation covered. For a decision table, generate proof input from the table the application actually uses and check for drift. A complete table can still route a closed case back to the queue. Exercise decoding and dispatch separately when the proof excludes them.

Require explicit review of any weakened claim or new assumption. For Lean, check the expected theorems and their dependencies and reject incomplete proofs. A proof about a model needs an explicit connection to the shipped code.

### Model checking with EveryState

When correctness depends on event order, model one user promise in TLA+. Include the steps where another operation can intervene. Treat a step as atomic only where the implementation enforces it. Bound the actors and inputs. Include delays, retries or lost replies when relevant. [EveryState and its formal verification skill](https://github.com/mattzcarey/everystate/tree/main/skills/formal-verification)

Map each step of a counterexample to the source and replay the order through the real interface. Keep configurations for the original failure and the repair, plus the checker version, command, bounds and assumptions. A passing exhaustive run covers the states reachable in that model within those bounds.

## GitHub projects

Follow the project's delivery instructions. For projects that adopt this handbook's GitHub workflow, use `master` for a new repository and check the actual default branch of an existing one. Branch for large changes. Use local Git in a checkout or the GitHub API when working remotely. Commit messages describe the change without model attribution or co-author trailers. Commit and push verified work when the task includes delivery through that workflow. A request for an audit or a local check alone authorizes neither publication nor deployment.
