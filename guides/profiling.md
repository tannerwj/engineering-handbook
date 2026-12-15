# Improve performance from a profile

## Fewer and faster

Set a measurable goal before optimizing. Record what triggers the operation, how often it runs, how long it takes and which resources it consumes. **First remove unnecessary work. Then speed up the work that remains.** Verify the same outcome after each change. Once the goal is met, stop optimizing and keep measuring. [John Nunemaker’s Fewer and Faster](https://www.johnnunemaker.com/fewer-and-faster/)

Suppose a list of 50 expenses misses its load-time target and makes 50 payee lookups. If the rows refer to five distinct payees, try fetching each once within the request. Check the ordering and the handling of repeated and missing payees. Measure again. If the list now meets its target within budget, further query tuning can wait.

## Find where the work grows

Start with one operation someone actually performs, such as opening a page, syncing a feed, or calling an MCP tool. Write down what should determine its cost. For example, an incremental sync of 100 transactions should mostly depend on the incoming records and the reconciliation window. Five more years of stored history should add little work.

1. **Capture the operation through its normal entry point.** Record the version, environment, workload and result. Group dependency calls by the route, job or command that issued them. For each caller, measure its volume, calls per operation and duration per call. Time the whole operation separately because calls can overlap. For slow requests, separate CPU time and waits. For queries, distinguish statements, rows scanned, rows returned and rows written. For allocation pressure, capture allocations during the operation and measure retained memory separately if investigating a leak.
2. **Hold the request fixed and vary one input at a time.** Replay the same recent payload against short and long histories. Then hold history fixed and vary account count. For matching or grouping code, try repeated keys and mostly unique keys at the same row count. Exercise the case where inputs or links are absent. These comparisons reveal which work scales with history, fan-out, collisions or an unused branch.
3. **Test one explanation.** Follow a wide CPU stack back to its caller, or inspect the query plan behind a large scan. Count the operation you think is repeated. If a page loads transactions before checking whether it has a linked account, measure both linked and unlinked households. If a loop revisits used matches, preserve the input order and count or time the repeated-key case.
4. **Compare behavior and cost together.** Run old and new code on independent copies of the same fixture and compare the complete response. For writes, compare persisted rows, decisions and replay outcomes. Include a case where the tempting shortcut would fail, such as two transfers competing for a match across a reporting cutoff. Then repeat the same measurement. For timings, warm both versions consistently, report the statistic and run count, and keep a common-case control.
5. **Check the deployed operation.** Record the serving version and exercise the affected route. Compare request count, CPU, database work or latency over comparable traffic, including sample size. A production smoke test verifies behavior. A claim about fleet cost needs production volume and resource measurements.

## Decide when latency, cost and quotas disagree

Compare the cost of one **successful user operation** with the same answers, ordering guarantees and consistency. Count every request, page, retry and discarded partial result. SQL executions measure how often the application enters the engine. Rows read measure storage work. Either counter can increase while elapsed time falls. Time the operation end to end and use the counters to explain the timing.

| Decision | Evidence to collect | Selection rule |
| --- | --- | --- |
| Interactive request | Correct results, p95 latency and errors at representative concurrency, including other readers sharing the resource | Choose a method that meets the latency target and fits the budget. |
| Recurring export | Time to first page, time to completion, contention, restarts and cost per completed export | Among methods that meet the deadline and consistency requirements, choose the lowest total cost. |
| Quota-bound install | Remaining allowance for each meter divided by units per completed operation | The smallest quotient gives the number of additional complete operations the install can support. |

For paid usage, multiply each change in metered units by its **marginal** unit price and sum the changes. Apply included usage to the account's projected monthly totals when estimating a bill. State the rates, date, plan, traffic mix and any unmeasured costs. Client elapsed time includes network waits. Use provider metrics for Worker CPU and billable object duration.

**Worked example.** A Cloudflare graph export took 12.06 seconds with 1,281 HTTPS calls and 52,502 rows read. A revision-pinned cursor returned the same 24,576 assignments in 3.50 seconds, with 25 calls and 76,051 reads. These are medians of three staging scans per method from one client through LAX. Each HTTPS call invoked one Worker and one Durable Object RPC. At the December 2026 Standard overage rates, a million such pairs cost $0.45 and a million SQLite rows read cost $0.001. The break-even on those meters is **450 additional rows per request pair saved**. This change spent 23,549 / 1,256 ≈ **19**. The request-and-read subtotal per million exports fell from $628.95 to $87.30 before compute and allowances. SQL statement count has no separate line item here. [Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/) · [Durable Objects pricing](https://developers.cloudflare.com/durable-objects/platform/pricing/)

Free quotas can reverse that decision. With the full daily allowances of 100,000 requests on each service and five million row reads, the original export fits at most 78 times per day on those meters. The cursor fits 65 times because it exhausts reads first. Recalculate for the actual installation, including other traffic, changes in fan-out and CPU limits.

## Worked examples

| Question | Controlled comparison | What changed |
| --- | --- | --- |
| Does an incremental sync scale with stored history? | Same 100 incoming transactions and one account, with one year and five years of synthetic history. Local D1 rows read grew from 4,908 to 20,802. | Looking up incoming IDs and indexing the reconciliation query brought the two runs to 1,432 and 1,426 reads. The balance decisions and write counts matched. |
| Does the distribution of values matter? | Same 7,300 synthetic transactions. With repeated transfer amounts, the matcher repeatedly visited deposits it had consumed. Unique amounts had no such backlog. | Remembering the consumed prefix brought median local cash-flow computation from about 52 ms to 1.5 ms across seven timed runs. The unique-amount control stayed near 1.5 ms. |

A useful handoff fits in a paragraph. Name the operation, fixture and environment. Give the before and after in the same units, the behavior checked, and the case that saw little benefit. Record how to replay the comparison. Keep a regression test for a concrete failure or a stable work bound when it would catch a recurrence. A machine-specific timing from one investigation belongs in the measurement report.

For local CPU and allocation capture, deployed profiles, startup checks and checked load tests, see [Edge performance tools](edge-performance.md). For runtime-specific collection, see [D1 workload profiling](d1-profiling.md), [Worker profiling](cloudflare.md#profile-a-deployed-worker), [Cloudflare request attribution](cloudflare.md#attribute-a-slow-request-before-changing-code) and [MCP cost and performance](interfaces.md#measure-mcp-cost-and-performance).
