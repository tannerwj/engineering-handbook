# Effect and Effect UI

Effect is an option for TypeScript applications and libraries. It gives teams a shared way to express what an operation returns, how it can fail and which services it needs. The same model supports asynchronous work, concurrency and resource management. [Effect documentation](https://effect.website/)

Effect UI is an option for TypeScript frontends. Components describe their state, the messages that change it and the commands they can run. Teams can use Effect in application code with their existing frontend, or choose Effect UI when they want that model in the interface too. [Effect UI](https://ui.effect.website/)

When building a screen with Effect UI, define named cases alongside the component. Supply test layers at the command boundary. Reuse each case for in-memory assertions and browser renders. [Test UI states directly with Effect](../guides/effect-ui-testing.md) walks through a lost import response, a retry and a partial result.

## Move one dependency out of async-local storage

Node's `AsyncLocalStorage.run` makes a value available to asynchronous work started inside its callback. A helper can call `getStore()` without its caller seeing that dependency in the function signature. Start a migration with one such helper. If only one caller needs to pass a tenant ID, a function argument may be sufficient. When several operations need the same authenticated request context, an Effect service lets each operation declare that requirement. [Node async context](https://nodejs.org/api/async_context.html#class-asynclocalstorage) · [Effect services](https://effect.website/docs/v4/requirements-management/services)

For example, a receipt count needs the authenticated tenant and a store that can count its receipts. In `Effect.Effect<A, E, R>`, `A` is the success value, `E` is the expected failure type, and `R` lists the services still required to run the program. A layer describes how to build and supply an implementation. Here the tenant lasts one request, while the store can use an application-owned pool. This example uses Effect 4.2.1. [Effect layers](https://effect.website/docs/v4/requirements-management/layers)

```ts
import { Context, Effect, Layer } from "effect"

class RequestTenant extends Context.Service<RequestTenant, { id: string }>()("RequestTenant") {}
type StoreUnavailable = { readonly _tag: "StoreUnavailable" }
class ReceiptStore extends Context.Service<ReceiptStore, {
  countFor: (tenantId: string) => Effect.Effect<number, StoreUnavailable>
}>()("ReceiptStore") {}

const receiptCount = Effect.gen(function* () {
  const tenant = yield* RequestTenant
  const store = yield* ReceiptStore
  return yield* store.countFor(tenant.id)
})

const countForRequest = (authenticatedTenantId: string) =>
  receiptCount.pipe(Effect.provideService(RequestTenant, { id: authenticatedTenantId }))

const testStore = Layer.succeed(ReceiptStore, {
  countFor: (id) => Effect.succeed(id === "north" ? 2 : 0)
})
```

At the HTTP boundary, authenticate the request before supplying its tenant. Run the resulting program with the application's store layer. During migration, an adapter can read an existing async-local value once at that boundary and reject a missing identity there. This also gives a job or CLI an explicit place to supply its own authorized context. For resources such as connections, register cleanup in the scope that acquired them. Keep request-owned values out of shared layer instances. [Executor's request middleware](https://github.com/UsefulSoftwareCo/executor/blob/b2efc7678a076069feef9e947e25521207fe3749/apps/hosted/server/src/implementation/request-services.ts) · [Office Hours scoped checkout example](https://github.com/Effect-TS/office-hours/blob/62a6c4f3c8034cc1c34b44b6a595d8de21b1d4bd/packages/module-of-the-week/src/0002-rcmap/git.ts)

Check two boundaries. First, try to run `countForRequest("north")` before providing the store. The typecheck should identify the missing service. Then run `Effect.runPromise(countForRequest("north").pipe(Effect.provide(testStore)))` and repeat with `"south"`. Expect 2 and 0. In the migrated application, hold one authenticated request open while the other reads, then finish the first. Verify both responses against independently seeded tenant data. Also exercise the real store's failure through the handler so its existing response contract survives the migration.

## Find examples that fit the project

Start with the version in the project's lockfile. Read one matching upstream example and its test before copying an API from a talk or starter. Michael Arnaldi demonstrates keeping a source checkout and extracting small guides for recurring decisions. A link to a pinned file and the local command that exercises the pattern can serve the same purpose in a smaller project. [Arnaldi’s workshop](https://www.youtube.com/watch?v=Wmp2Tku2PrI) · [Upstream layer composition](https://github.com/Effect-TS/effect/blob/97bb35b0d030a3423dd7ddb3517adfe7a1e4592b/ai-docs/src/01_effect/03_services/20_layer-composition.ts) · [Upstream layer tests](https://github.com/Effect-TS/effect/blob/97bb35b0d030a3423dd7ddb3517adfe7a1e4592b/packages/effect/test/Layer.test.ts)

| When deciding | What to read |
| --- | --- |
| How to expose one operation through a CLI, HTTP or MCP | [Rat Stack’s file inspection example](https://ratstack.sh/lore/one-capability-every-surface) separates the contract from the handler so a client can import the schemas alone. Share the operation when a second caller needs it. Choose which callers may invoke it on each interface. [Handbook review](../research/2026-12-rat-stack.md) |
| How to supply live and test dependencies | Compare ShaleDB's two database layers. The test layer substitutes storage and background-work implementations while preserving the service consumed by callers. [ShaleDB wiring](https://github.com/dmmulroy/shaledb/blob/15dbcdcb17d3b031fcb9fda0d1599ad9491d3d83/packages/lsm-cloudflare/src/db-services.ts) |
| Which failures belong on a service method | Dillon Mulroy’s inventory client distinguishes insufficient stock from a failed inventory request. His SDKs show typed client operations and scoped socket cleanup. [Workflow pool inventory client](https://github.com/dmmulroy/cf-workflow-pool/blob/73e0f2f5d3b72d85a17384638716c4b0490e16aa/apps/benchmarks/src/inventory-client.ts) · [Rex client service](https://github.com/dmmulroy/rex-sdk/blob/3abc1b2183b511d9241a1216b0f10bb4aef3de0c/src/client-service.ts) · [Herdr SDK](https://github.com/dmmulroy/herdr-ts-sdk/blob/0ee867a6c4dcef29f9a7d5da9832b97c2f99d4f8/README.md) |
| Where to adopt Effect in an existing backend | Mulroy explains the Vercel Domains migration. Typeonce walks from an HTTP contract to a backend implementation using the older `@effect/platform` APIs. Use the project's installed major for imports. [Vercel Domains talk](https://www.youtube.com/watch?v=VZpr91dU03c) · [Effect: The Good Parts](https://www.youtube.com/watch?v=VR_MQH3opc8) · [Typeonce backend walkthrough](https://www.typeonce.dev/article/how-to-implement-a-backend-with-effect) |
| Where to assemble a larger application | Rhys Sullivan's starter composes its Convex client and observability layers in the bot runtime. Its React pagination hook shows how an Effect Atom result becomes items, loading state, an error and a load-more action. [create-epoch-app runtime](https://github.com/RhysSullivan/create-epoch-app/blob/b3b18589da9652791f6edf3ae7fa34a139b5fefd/apps/discord-bot/src/core/atom-runtime.ts) · [React pagination hook](https://github.com/RhysSullivan/create-epoch-app/blob/b3b18589da9652791f6edf3ae7fa34a139b5fefd/packages/ui/src/hooks/use-paginated-atom.ts) · [Sullivan’s Effect Days session listing](https://effect.website/effect-days/schedule) |
| Which conventions to consider for a v4 project | Kit Langton's guide identifies the upstream revision it targets and routes readers to focused references on services, schemas and testing. [Effect skill](https://github.com/kitlangton/skills/blob/71195e36024ebd2e66c5beac946e81eafd5abc43/skills/effect/SKILL.md) |
