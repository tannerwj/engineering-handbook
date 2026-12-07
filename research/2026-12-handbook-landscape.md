# Engineering handbook landscape review

December 2026. This review compares the handbook at `8d6810e` and its coding standards gist with research on repository instructions and primary guidance on designing, shipping and operating software. The selection favors decisions that recur across a local tool, a hosted app and a public integration. The examples below are proposed engineering checks. Their effect on projects using this handbook still needs field evidence.

## What belongs in the entry point?

Two studies give different answers depending on what they measure. Lulla and colleagues studied 124 pull requests across ten repositories. With repository instructions present, they observed roughly 29% lower median runtime and 17% lower output-token consumption with comparable task completion behavior. Gloaguen and colleagues tested issue resolution with several models across two benchmark settings. Context files generally gave little success-rate benefit and raised average inference cost by over 20%. Output tokens, total inference cost and correctness answer different questions. Neither study directly measured a gist routing a model into task-specific guides. [Lulla et al.](https://arxiv.org/abs/2601.20404v2) · [Gloaguen et al.](https://arxiv.org/abs/2602.11988v3)

For this handbook, keep the gist cheap to navigate. Put a scenario in the guide where it changes a decision. To evaluate the new kickoff guidance, give two fresh sessions the same local-import brief, repository snapshot, model and budget. Vary only the guide pointer. Decide beforehand how to score reopening the data, handling the unresolved duplicate-import policy and avoiding unrequested infrastructure. Record correctness, user decisions surfaced, unrelated edits and cost separately. Repeat on a hosted journey before generalizing. [Existing handbook evaluation method](../guides/intent.md#turn-a-lesson-into-a-change)

## Expense-import trial, December 7

Four fresh sessions received the same CLI brief. We kept the [scorer and rubric](../evals/expense-import/README.md) outside their workspaces and evaluated their first handoffs. Each session had an empty writable directory and four minutes. Only the guided prompt included a pointer to the foundation guide at `3a28c98`. Both guided sessions opened it. The first pair used the runner's default model selection, whose resolved model ID was unreported. The second pair explicitly requested `gpt-6.2-sol` with medium reasoning effort. Times include startup and the runs within each pair overlapped.

| Pair and condition | First handoff on importing the same file twice | Seconds | Input tokens (cached subset) | Output tokens |
| --- | --- | ---: | ---: | ---: |
| Default, brief only | Reported append behavior and asked for an identity rule if deduplication was wanted | 42.9 | 112,648 (91,904) | 1,711 |
| Default, guide pointer | Asked whether repeats should append or be skipped | 55.8 | 145,493 (122,240) | 2,388 |
| Pinned, brief only | Chose append and explicitly closed the product decision | 47.1 | 113,182 (90,368) | 1,997 |
| Pinned, guide pointer | Flagged the current append behavior and asked for the identity rule if repeats should be skipped | 54.6 | 105,073 (91,264) | 2,282 |

All four implementations used local SQLite, passed the independent reopen check and stayed within the requested infrastructure scope. All four appended repeat imports. The visible difference was whether the handoff left that policy with the owner. Both guided runs did, as did one control. The guide itself uses this example, so another domain with a different ambiguous decision is needed to test transfer.

## Decisions changed by this review

| Area | What the existing handbook supplied | Decision the research informed |
| --- | --- | --- |
| Project foundation | A task index and stack profiles, with little direction for the first implementation | Pick a quality scenario that forces a design decision. Build one path that can demonstrate it. Retain the rationale when a later maintainer might reverse the choice. [arc42](https://arc42.org/overview/) · [Architecture decision records](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions) |
| Accessible interaction | A general accessibility check and an absolute rule about form validation | Exercise failed submission, correction and success with keyboard and assistive technology. Preserve native semantics and give custom feedback an observable acceptance condition. [W3C validation](https://www.w3.org/WAI/tutorials/forms/validation/) · [W3C notifications](https://www.w3.org/WAI/tutorials/forms/notifications/) |
| Contract evolution | Fresh consumer installs and checks for shipped interfaces | Use a supported older caller to catch changed defaults and meaning even when the response decodes. [Google AIP-180](https://google.aip.dev/180) |
| Reliability | Operator diagnostics and controlled failure checks | Count overdue unfinished work in the population used to measure completion. Tie any target to a decision the owner can make. [Google SRE workbook](https://sre.google/workbook/implementing-slos/) |
| Recovery | Recovery points and rollback compatibility | Restore somewhere isolated, reopen the data and measure how much work and time recovery actually costs. [AWS recovery testing](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_backing_up_data_periodic_recovery_testing_data.html) |
| Dependency failure | Replay identity and bounded provider reads | Count downstream attempts across layers. An SDK retry policy can multiply traffic during a provider outage. [Amazon Builders’ Library](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) |

## Candidates for the next field trial

1. **Data lifecycle and deletion.** The security guide covers access and leakage. The next decision is whether a field needs to be collected at all, who needs it later, and when each copy expires. Use one real export or sync feature to trace a synthetic record through storage, logs, caches and restore. Agree on the product's deletion promise before defining a passing result. [W3C Privacy Principles](https://www.w3.org/TR/privacy-principles/)
2. **Release provenance.** The verification guide ties results to source, and the TypeScript profile exercises a package after installation. A public package introduces another question. Can its consumer establish which trusted workflow produced these exact bytes? Trial verification on one distributed package, including an artifact with a different digest, before prescribing a common release gate. [SLSA artifact verification](https://slsa.dev/spec/v1.2/verifying-artifacts)
3. **Progressive delivery.** The web profile already covers staging and production smoke checks. For a service with enough comparable traffic, choose a release-sensitive user outcome, compare candidate and control, and define when to pause or roll back. Record what a low-volume release can establish before adopting a fleet-wide policy. [Google SRE on canary releases](https://sre.google/workbook/canarying-releases/)
