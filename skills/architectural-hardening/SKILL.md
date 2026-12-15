---
name: architectural-hardening
description: Audit a live product flow for duplicated rules, conflicting state owners, or lifecycle races, or carry a scoped architectural refactor through verification and independent review.
---

# Architectural hardening

Start with the requested flow and the project's requirements. For an audit, deliver ranked candidates with evidence, the user or maintainer affected, and the smallest check that would settle each finding. For implementation, take the highest-impact demonstrated issue within scope through one complete change. Repeat only within the requested scope and budget.

## Trace a live flow

Follow a shipped entry point through its callers, state reads and writes, and external effects. Include jobs, configuration, feature flags and public consumers where relevant. Identify the decision that several callers make independently, or the point where two operations can disagree. Rank candidates by consequence, reach and evidence. Mark uncertain usage explicitly. Before removing a path, account for dynamic entry points, older persisted data and supported external callers.

For repeated work, count and time calls through one complete operation. Moving duplicate reads into a shared helper can still leave every caller issuing a query. Find where the result can be reused safely within the same authorization scope and freshness requirements. Verify the call count falls and the results stay correct before tuning the remaining reads. [Fewer and faster](https://github.com/tannerwj/engineering-handbook/blob/master/guides/profiling.md#fewer-and-faster)

For MCP flows, inspect available, authorized tool sequences and feedback. Count affected runs and check whether repeated calls reflect pagination, polling, retries or work the caller must reconstruct. If the server sees only individual calls, reproduce the task with a synthetic client before inferring a pattern. Compare the old and proposed interfaces on the same task, checking the final result, permissions and cost across all attempts. [Agent interface design and analytics](https://github.com/tannerwj/engineering-handbook/blob/master/guides/agent-interfaces.md)

## Make one change

State the observable promise and give a small example that could violate it. For a structural change, capture existing behavior at the affected boundary. For a bug, establish the intended outcome independently and demonstrate the failure on the old code. Surface ambiguous product choices while they can still affect the work.

Choose the change that addresses the demonstrated cause. A shared rule can move into one domain function called by each affected entry point. A stale response may need a change only where the view accepts a result. For a persisted transition, inspect what the store enforces when two writers act on the same prior state. Trace any external effect through commit, interruption and retry. Migrate affected callers and remove the superseded path once its contracts are accounted for.

## Verify and review

Choose evidence that can expose the failure. For example, start two searches, complete the newer one first, then resolve the older one with an error. Check that the newer results remain visible and another search still works. Controlled completions make this order repeatable. For a protocol with many interacting retries or leases, consider a bounded concurrency model. For a finite decision table, consider a proof over exported production data. Use a source check when a recurring violation can be detected reliably on the normal merge path. [Handbook verification guide](https://github.com/tannerwj/engineering-handbook/blob/master/guides/verification.md)

Run the project's relevant gates. Give a fresh read-only reviewer the requirement, diff and checks. Ask them to find a concrete event order, caller or input that breaks the promise, or a simpler ownership boundary that handles the same cases. Resolve confirmed findings and rerun affected checks. If independent review is unavailable, record it as outstanding.

Finish when the scoped change preserves the supported contracts, the targeted checks pass and review findings are accounted for, or when the budget or a blocking decision ends the wave. Report the behavior changed or preserved, exact checks and outcomes, review status and the highest-impact remaining candidate. Identify unfinished work explicitly.
