# Where Rat Stack fits the handbook

December 2026. Compared the [handbook at 1fac53b](https://github.com/tannerwj/engineering-handbook/tree/1fac53b) with [Rat Stack at 6989d76](https://github.com/joelhooks/rat-stack/tree/6989d7631ae544f8771ccd90f03ddb27ea495f72).

Use Rat Stack as a collection of worked examples for Effect projects. Link the example that answers the current question from the [Effect profile](../profiles/effect.md). Keep the [first working journey](../guides/project-foundation.md) in charge of what a project scaffolds. Rat Stack’s [removal guide](https://ratstack.sh/skills/keep-or-cut) shows how much a CLI alone can leave out.

## Check the examples readers actually copy

Rat Stack [extracts TypeScript from its documentation](https://github.com/joelhooks/rat-stack/blob/6989d7631ae544f8771ccd90f03ddb27ea495f72/apps/site/scripts/doc-fences.ts) and [tests that a broken example reports its source and line](https://github.com/joelhooks/rat-stack/blob/6989d7631ae544f8771ccd90f03ddb27ea495f72/apps/site/test/doc-fences.test.ts). This handbook has seven TypeScript blocks at the reviewed revision. Five form one [UI walkthrough](../guides/effect-ui-testing.md). Check those five together from the Markdown in a clean directory. The [cursor ownership example](../profiles/typescript.md#enforce-cursor-ownership-at-the-module-boundary) needs a project module and an intentional type error, so it needs a different fixture.

The UI walkthrough used a separate snapshot even though [Effect 4.2 shipped the UI helpers](https://github.com/Effect-TS/effect/releases/tag/effect%404.2.0). With Effect 4.2.1, switching the imports to `effect/ui` removed the tarball download. Strict compilation and six behavior tests passed. Playwright matched all eight images generated with the old snapshot on the same machine. Both versions compiled, so a typecheck alone would have missed the redundant dependency. Check the package exports when updating a guide's pinned version.

## Three patterns to try in applications

| When it pays off | What to try | Check that would catch a mistake |
| --- | --- | --- |
| A second interface exposes the same operation | Share [input, output, failure schemas and a handler](https://ratstack.sh/lore/one-capability-every-surface). Each adapter authenticates its caller, selects the operations it exposes and formats the result. | Read the same import through HTTP and MCP. Expect the same saved and rejected counts. Try a batch owned by another tenant through both and check that neither reveals its contents. |
| A test store substitutes for persistent storage | Run the same behavior suite against each implementation. Rat Stack’s [run log tests](https://github.com/joelhooks/rat-stack/blob/6989d7631ae544f8771ccd90f03ddb27ea495f72/packages/database/test/run-log.test.ts) use local SQLite and PGlite layers. | Give two tenants records with the same provider ID. Include tied timestamps at a page boundary. Check tenant isolation and the exact second page. Keep database-specific checks for transaction behavior. |
| A request can finish while required work remains | Name what has committed when the caller gets a receipt and who will resume unfinished work. [Rat Stack’s recovery test](https://github.com/joelhooks/rat-stack/blob/6989d7631ae544f8771ccd90f03ddb27ea495f72/packages/core/test/join-answer-at-commit.model.test.ts) exercises immediate delivery and a later recovery path. | Extend the [provider sync replay](../guides/provider-sync.md#replay-an-expired-lease). Stop the worker after commit and before dispatch, then restart with a fresh process. Verify the pending operation is found and retried with its original identity. |

Start with the first row when a second caller needs the import lookup. Give a failure its own tag when it changes what the caller should do. A temporary outage can offer a retry. A missing batch and one the caller cannot access may need the same public response to protect account privacy. Change the wording of that response and verify the client still makes the right decision. [Rat Stack on typed errors](https://ratstack.sh/skills/effect-style)

For the recovery case, also test a slow provider. Hold its reply open with a one-connection pool and have another request read the stored receipt. It should succeed before the reply arrives. This catches a worker that holds a database connection across unrelated network I/O. [Rat Stack’s connection lease test](https://github.com/joelhooks/rat-stack/blob/6989d7631ae544f8771ccd90f03ddb27ea495f72/packages/database/test/connection-lease.test.ts)

## What to leave upstream

Use [model-based testing](https://ratstack.sh/lore/model-based-testing) when the order of events matters. Keep a small independent model of the expected outcomes. A project can generate histories against its existing reducer before deciding whether it needs XState. Keep [Alchemy under evaluation](../guides/cloudflare.md#tools-under-evaluation) and use [Abacus](../profiles/typescript.md#source-gates) for existing source checks. Rat Stack’s [repository rules](https://ratstack.sh/AGENTS.md) assume its own packages, deployment process and tool versions.
