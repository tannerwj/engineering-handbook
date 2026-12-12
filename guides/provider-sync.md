# Change a provider sync

Identify the source of truth, the scope of a record ID, what constitutes a complete response and which local decisions survive refresh. Check the result after reopening the store.

## Worked example

A user approved a balance of 105 after a feed reported 100. In this product the approval stands until the feed amount changes. A newer feed timestamp with the same 100 should leave the balance at 105. In a separate run from the same starting state, a feed amount of 110 should win. A calculator given the right historical row cannot detect a loader that omitted it.

### When does absence mean deletion?

Find the provider's contract for the exact tenant, filters and time window. A complete list of **changes** can be empty while every existing record is still present. Treat absence as deletion only when the source promises an authoritative snapshot for that scope and the product calls for deletion.

Seed record A in two tenants. Sync the first tenant and check both stores after each independent run.

| Response | Expected result for a product that mirrors the provider |
| --- | --- |
| First page omits A, next page fails | Keep A. A partial snapshot cannot establish removal. |
| Complete change feed contains no events | Keep A. Nothing changed. |
| Complete snapshot omits A inside the covered window | Remove A from the first tenant's mirror. Preserve records outside the window. |
| Explicit deletion event for A | Apply the deletion to the first tenant under the event ordering rules. |

The second tenant keeps A in every case. Record partial results and optional-step warnings alongside the run outcome.

## Data integrity

**Overlapping claims.** Two transactions can both observe that no claim exists. For a new claim, enforce uniqueness in the store on the business identity, such as tenant and import ID. For an existing row, condition the update on the expected state or version. Check which write succeeded. A `WHERE NOT EXISTS` predicate alone gives no portable concurrency guarantee.

**Related writes.** Update counters and history with the winning transition in the same transaction where possible. A timestamp cannot identify the winner when two callers share a millisecond. Overlap equal and opposing requests and inspect the final state, counters and history.

**External effects.** If a notification must survive interruption, record pending delivery with the transition in one transaction. Give it a stable ID and check what the recipient observes after rollback, a crash just after commit and a retry after delivery. A pending record alone cannot prevent duplicate delivery to a recipient that cannot recognize retries.

## Replay an expired lease

Suppose an import worker that loses its lease must discard its provider response. Use a disposable store, the real claim and completion handlers, a controllable provider response and a clock shared by the lease checks.

1. A claims the import and starts a provider read. Hold its response.
2. Advance the authoritative clock past expiry. B claims the same import with a new lease identity, saves page B and advances the cursor.
3. Release A's older page. Let its completion run, then reopen the store. Page B and its cursor should survive, A's rows should be absent and the completion history should contain only B's successful transition.

Check lease identity and validity at the write that commits the page and cursor. Also try expiry with no replacement worker. That catches a check that compares only the lease ID. If the store owns expiry time, changing only a worker clock exercises a different event order. Keep the ordered events and expected records so the regression runs without sleeping.

When several modules can write the cursor, the [TypeScript ownership example](../profiles/typescript.md#enforce-cursor-ownership-at-the-module-boundary) shows how to check the public entry point.

## Bound retries

For a retryable create, save a [stable operation key](interfaces.md#writes-with-uncertain-outcomes) before the first attempt and reuse it on offline replay. Lose the reply after commit and verify that replay recovers the same owned entity. If the provider cannot recognize a replay, reconcile the uncertain result before risking another write.

Count attempts at the provider boundary. Three attempts by a worker around three attempts by an SDK can turn one failing read into nine calls. Choose where retries belong, respect throttling and the operation deadline, and spread retries when many callers may recover together. Exercise a persistent transient failure with a controlled clock and check total calls and terminal outcome. [Amazon Builders’ Library on timeouts and retries](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)
