# Change a provider sync

Use this when importing, refreshing or reconciling external records. Write down the source of truth, the identity of a record, what a complete response means, and which local decisions survive refresh.

## Data integrity

When several modules can write the sync cursor, the [TypeScript ownership example](../profiles/typescript.md#enforce-cursor-ownership-at-the-module-boundary) shows how to check the public entry point.

**Retryable creates.** Generate a stable operation identity before the first
network attempt and reuse it on offline replay. Verify response loss after the
server commits, not just failures before a request reaches it; replay must
return the same owned entity instead of creating a duplicate.

**Concurrent side effects.** Gate counters and derived history on the unique
identity of the winning insert or claim, not timestamp equality. Concurrent
requests can share a millisecond while using different retry keys. Verify
overlapping same-answer and opposing-answer requests, including the resulting
counters and history, rather than only sequential retries.

**Claims are atomic.** "Check then write" is two statements and a race. Use a
conditional write (`WHERE used = 0`, `WHERE NOT EXISTS …`) and act on whether
it changed a row.

**External effects after commit.** If a transition triggers a notification, check what the recipient should observe after rollback, a crash immediately after commit, or a retry after delivery. When delivery must survive a crash, record the pending notification in the same transaction as the transition. Give it a stable identity so the delivery path can recognize a replay. Verify recovery against the promised delivery behavior.

## Replay an expired lease

Suppose an import worker that loses its lease must discard its provider response. Use a disposable store, the real claim and completion handlers, a controllable provider response and a clock shared by the lease checks. Start at a known time and drive this order explicitly:

1. A claims the import and starts a provider read. Hold its response.
2. Advance the authoritative clock past expiry. B claims the same import with a new lease identity, saves page B and advances the cursor.
3. Release A's older page. Let its completion run, then reopen the store. Page B and its cursor should survive, A's rows should be absent and the completion history should contain only B's successful transition.

Check the lease identity at the write that commits the page and cursor. An earlier ownership check can pass before B takes over. If the store owns expiry time, control that boundary in the fixture. Changing only a worker clock would exercise a different event order. Keep the ordered events and expected records with the regression so another run can reproduce it without sleeping.

## Worked example

A user approved a direct balance of 105 after a feed reported 100. The feed refreshes with 100 and a newer timestamp. In a product where approval stands until the feed amount changes, the displayed balance stays 105. In a second fixture the feed reports 110 and the new value wins. Exercise the real persistence and reload path with both fixtures. A calculator given the correct historical row cannot detect a loader that omitted that row.

Before interpreting absence as deletion, verify the requested window completed. Exercise a truncated page set and a complete empty window for the same tenant. Assert which existing records survive. For multi-tenant data, include a second tenant with the same provider record ID.

For a retry, classify the operation and failure first. A bounded provider read can honor throttling. Replaying a write needs an operation identity that survives a lost acknowledgement. Verify the committed state after replay. Record partial results and optional-step warnings alongside the run outcome.

Count attempts at the provider boundary, including retries inside its SDK. Three attempts by a worker around three attempts by an SDK can turn one failing read into nine calls. Choose where retries belong, bound them by the operation's deadline, and spread retries when many callers may recover together. Exercise a persistent transient failure with a controlled clock and check both the total calls and the terminal outcome. [Amazon Builders’ Library on timeouts and retries](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)
