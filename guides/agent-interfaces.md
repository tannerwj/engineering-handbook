# Agent interface design and analytics

Start with a decision a maintainer can make. Suppose an agent calls `list_accounts` and then `list_transactions` three times to answer “How much did I spend last month?” Those calls could be three pages, three accounts or three attempts to recover from a confusing result. Each explanation suggests a different change. [Han Lee on MCP server analytics](https://leehanchung.github.io/blogs/2026/12/05/agent-analytics-mcp-servers/)

## Design for the caller's decision

Write down what a correct answer or completed action looks like. Give the tool a name the caller would search for. Explain when to choose it over its nearest alternative, which defaults affect the answer and what a write changes. Return enough information to tell whether the result is complete. For a monthly total, identify the period, currency and included accounts. For a page of transactions, expose how to get the next page. Give a caller facing an invalid date range the accepted format and a way to correct it.

| Observed pattern | Check before changing the interface | Change worth testing |
| --- | --- | --- |
| A caller reports finding “export” only after trying “download” | Was the tool available to that caller? Where did search run? | Add the missing vocabulary to the description or search index. |
| Callers frequently choose a neighboring tool first | Can a reader distinguish the two descriptions using only the published catalog? | Explain which question each tool answers and give one distinguishing example. |
| A read often returns an empty page | Compare a known match, a genuinely empty period and a caller with limited access. | Clarify filters and continuation behavior while preserving visibility rules. |
| Several clients fetch every page and calculate the same total | Verify they use the same rules for refunds, transfers and period boundaries. | Try a shared summary operation and keep the detail path for callers that need individual records. |

For a missing capability, use the existing [feedback channel](product-feedback.md) with the caller's authorization. Capture the desired outcome and workaround. A report can explain a sequence that looks ordinary in logs.

## Measure what the server can see

Start with the existing [tool completion events](interfaces.md#measure-mcp-cost-and-performance). Choose the smallest additional signal that can settle the question.

- **Intent.** If two uses of a tool call for different fixes, let callers supply an optional category such as `monthly_spending`. Map absent or unrecognized categories to `unknown`. Keep free-form task descriptions, search text, raw arguments and results out of automatic telemetry. Describe collection, access and retention to callers.
- **Run.** When the client can group calls for one task, accept an optional opaque, short-lived `run_id`. Scope correlation to the authenticated caller and tenant. Keep authorization and [write replay keys](interfaces.md#writes-with-uncertain-outcomes) independent of that ID. A client that omits both analytics fields can still use the tool. [MCP guidance on cross-call state](https://modelcontextprotocol.io/specification/2026-07-28/server/tools#stateful-tools)
- **Sequence.** Distinguish first pages, continuations, polls and confirmed retries where observable. Concurrent calls can finish out of order. Use a client step number or trace relationship when order matters. For code mode, look inside the top-level `execute` call at the names and outcomes of dispatched operations.

Sample whole runs for sequence analysis. If the analytics sink stalls, drop optional events, count the loss and let the operation finish. Test with an older client, an unavailable sink and two tenants reusing the same run ID. Verify identical tool behavior and separate histories.

## Decide what to investigate

For each rate, give the numerator, denominator, window, catalog version and coverage. A search performed entirely in the client is invisible to the server. Silence after the last call leaves the task outcome unknown.

Suppose 30 of 100 successful first-page searches returned zero matches last week. In the 20 empty searches with complete follow-up traces, 16 led to a revised search and a tool invocation. Reproduce discovery with the vocabulary from an authorized report before building a new tool. The ten unlinked searches have unknown outcomes. Even the 16 invocations need a separate check for task success.

Rank candidates by consequence and affected runs. A single run making 50 attempts can dominate call volume. Count it once for reach and include all 50 attempts when measuring cost.

## Evaluate one change

Turn a confirmed problem into a synthetic brief in the user's words. Decide in advance which improvement would justify the change and which regressions would block it. Keep the expected answer and scoring rules outside the brief. Run the current and proposed catalogs in fresh sessions with the same client, model, permissions, data and budget. Let the caller choose the tools. Score the final answer, exported file or persisted change independently. Include a nearby task that should still work and a denied operation that must leave state intact. [Anthropic on evaluating tools](https://www.anthropic.com/research/writing-tools-for-agents)

**Worked example.** In this synthetic comparison, a summary tool should reduce calls while preserving every monthly total. Spending means posted purchases less refunds in the requested month. Transfers are excluded. The caller can see one account. The existing path lists accounts once and reads two transactions per page. Each row below is a separate trial with amounts in dollars.

| Records in the month | Expected | Existing answer (calls) | Proposed answer (calls) |
| --- | ---: | ---: | ---: |
| Purchases of 18 and 12 | 30 | 30 (2) | 30 (1) |
| Same purchases and a refund of 5 | 25 | 25 (3) | 25 (1) |
| Same purchases, refund and an outgoing transfer of 70 | 25 | 25 (3) | 95 (1) |

All eleven calls succeeded. The existing path answered 3 of 3 tasks correctly in eight calls. The candidate answered 2 of 3 correctly in three calls. Hold the release and keep the transfer case as a regression. Once fixed, repeat the comparison and check whether callers can still find individual transactions.

Report correct completions over all started trials, including timeouts. Divide total work across all attempts by correct completions to compare cost per success. If none succeeded, report the failed attempts and total cost. Measure elapsed time, tokens and backend work where relevant. A single summary call may still scan every row. Record the decision, evidence and remaining uncertainty, then check the same signal on comparable traffic after release.
