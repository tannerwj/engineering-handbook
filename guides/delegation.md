# Hand off a change

When one model plans and another implements, pass along the decisions that would be expensive to rediscover and the evidence behind them. A small, well-specified request can go straight to implementation.

## Write the brief

Name the outcome, the source of the rule, a nearby behavior to preserve and a way to observe both. Point to local files or commands you've verified.

For a new feature, settle the technical choices that constrain later work. For example, if an offline submission must survive a restart, have the client save its operation ID before sending. A server-generated receipt can be lost with the reply. Ask the implementer to demonstrate one [retry after a lost response](interfaces.md#writes-with-uncertain-outcomes) before building bulk submission. Leave local details like the storage helper to them.

For a bug, separate the symptom from the reporter's theory. Suppose a maintainer blames the CSV formatter for missing zeros. Here's a brief that leaves room for a different diagnosis.

> Fix the downloaded stock CSV. The inventory contract says a counted item with no stock exports as `0`. An item nobody has counted exports as an empty field. Both currently look empty in the download. Preserve the column order and the on-screen inventory view. Reproduce through the download, then run `npm run test:exports`. Show the two fields before and after. The formatter is one place to check.

Replacing every blank with zero would falsely report empty shelves for items nobody counted.

## Work from the brief

Check the local instructions and trace the [first wrong result](verification.md#find-the-first-wrong-result). If the query loses the zero, fix the query. If the original records already store both states identically and no other source distinguishes them, show the owner an example and [ask how to handle those records](intent.md).

Report the observed result, what you ran and any gap that matters. For example, “The download now contains `0` for an item counted as empty and an empty field for uncounted stock. Both were empty before. `npm run test:exports` passed. I couldn't check the inventory screen because the browser fixture was unavailable.”

## Review the result

Read the changed behavior against the original requirement. Look for a case the proposed fix could still get wrong. Here, try an ordinary count of 12 to catch a fix that writes zero for every counted item. Inspect the downloaded fields independently of the formatter. If the query also serves the screen, the missing browser check matters. If the change only touches CSV serialization, the diff may settle that concern.

When requesting a revision, give a concrete counterexample or identify the claim that still lacks evidence. Once the requested behavior and required checks are covered, leave unrelated improvements for separate work.
