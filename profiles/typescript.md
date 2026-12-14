# TypeScript projects

Use the project's package manager, compiler projects, lockfile and normal build entry point. A shared library, browser application and Worker can have different compilation targets. Trace the source and shipped artifacts covered by each check.

[Effect and Effect UI](effect.md) are options for TypeScript application and frontend development.

## Source gates

Use Abacus for type-aware oxlint, oxfmt, per-function ABC complexity, ratchets and configured size budgets. For new projects choose the matching preset, such as `typescript`, `vite-spa` or `cloudflare-worker`. The usual starting ABC budget is 60. Read the repository's configured budgets before changing code. Name the measured increase and reason when reviewing intentional baseline growth. [Abacus setup](https://github.com/tannerwj/abacus/blob/master/docs/getting-started.md)

Run the applicable checks through the normal commit, CI or release path. Compare standards changes against the actual review base with `abacus standards --base <revision>`. Use `--fail-on weakening` where the project requires that comparison to block. Use `abacus secrets` for the configured gitleaks scan. [Standards comparison](https://github.com/tannerwj/abacus/blob/master/docs/standards-changes.md)

## Enforce cursor ownership at the module boundary

Suppose a status screen may read the sync cursor, and only the sync module may advance it after saving a page. Give callers a public `readCursor` function. Move the low-level write inside the sync module, migrate its callers, and remove the old public export. Point a compile-only consumer fixture at the same module the screen imports.

```ts
import * as sync from "./sync";

sync.readCursor();
// @ts-expect-error External callers must have no direct cursor setter.
sync.setCursor;
```

Include the fixture in the project's typecheck. For a project using npm and a fixture project named `tsconfig.contract.json`, run `npm exec -- tsc --noEmit -p tsconfig.contract.json`. Temporarily restore the old callable export. The compiler should flag the unused error directive. Remove the export and rerun. The valid read also checks that the module resolves.

This protects the typed entry point. If the screen can still import a database writer directly, restrict that dependency at the package or import boundary and verify the old import fails in CI. Use the store-level [lease replay](../guides/provider-sync.md#replay-an-expired-lease) when testing whether an authorized writer still owns the page at commit.

## Pick the runtime evidence

Start with [the failure that could escape](../guides/verification.md#choose-the-smallest-useful-boundary). Let the compiler enforce declared types. Use runtime tests for behavior that can still be wrong in a well-typed program. A valid photo ID can point to the wrong original.

For parsers or pure calculations with a broad input space, use Hegel or the existing property-test library and retain minimized failing cases. For browser journeys using tester-army/e2e, run the shipped interface and wait for observable state. For a published package, exercise its real exports from a clean consumer install. A passing typecheck alone cannot detect missing files in the published package.

For Worker response headers, use a common Hono middleware or a wrapper on the exported fetch handler. Document required local secrets by name in `.dev.vars.example`. Worker observability, D1, and infrastructure trials are in [Cloudflare operations](../guides/cloudflare.md).
