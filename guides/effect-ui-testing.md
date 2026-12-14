# Test UI states directly with Effect

Use named states to reach a screen quickly. Choose a lasting test for the failure that matters. A state can be useful for design review without needing a test, an exact label or a screenshot baseline. [Decide whether to add a test](verification.md#decide-whether-to-add-a-test)

[Makisuo’s Bark demo](https://x.com/makisuo/status/2132451063848689931) shows 46 light and dark shell renders in 1.32 seconds with Rune and offscreen Metal. Bark’s [fixtures](https://github.com/Makisuo/bark/blob/0598e784c73e7a018137425fe5d3e00f45a30cbe/apps/ui/src/rune/fixture.ts) supply browser state directly. Its [offscreen checks](https://github.com/Makisuo/bark/blob/0598e784c73e7a018137425fe5d3e00f45a30cbe/apps/ui/src/rune/offscreen.ts) can also catch clipped controls and missed taps. The useful shortcut is skipping the navigation needed to reach each screen. Measure full user journeys separately.

## Start with one screen

After an [expense import](ui.md#show-what-actually-happened) loses its response, the user needs to check the original batch. Suppose the lookup fails once. Can they retry, recognize that work is in progress and get the correct saved and rejected counts after confirmation?

Keep the shipping model, messages, update function and view. Supply a controlled lookup at the command boundary. Drive the recovery once through the component. The four named states also let a designer jump straight to a particular view.

| Failure to catch | Where to start |
| --- | --- |
| A late reply overwrites a newer result | Use `Story` to vary settlement order. Check the affected outcome. Use `keepPending` when a command would otherwise block the next message. |
| A control sends the wrong command | Use `HtmlScene` to activate it and resolve the command explicitly. |
| Retry leaves the user stuck | Use `HtmlPlay.fromCase` with a controlled layer and test clock, as below. |
| A toolbar covers the action on a narrow screen | Use the [real browser](../profiles/web-services.md#choose-what-a-browser-test-observes) at that width and activate the control with ordinary input. |

Choose the row that exposes the risk. A single behavior rarely needs all four. Use the [Effect UI testing guide](https://ui.effect.website/#testing) and [upstream case example](https://github.com/Effect-TS/effect/blob/97bb35b0d030a3423dd7ddb3517adfe7a1e4592b/ai-docs/src/90_ui/10_testing/80_case.ts) for the boundary you need. In a project using Effect with another frontend, keep the same named inputs and service layers. Mount the existing component with its own renderer.

## Define the cases once

Use `props` for normal initialization, `model` to start at a known result and `messages` to exercise the real update path. A supplied model discards the result of `init`, including its commands. A seeded result alone cannot tell you whether a user can reach it. [Case semantics](https://github.com/Effect-TS/effect/blob/97bb35b0d030a3423dd7ddb3517adfe7a1e4592b/packages/effect/src/ui/testing/Case.ts)

<details>
<summary>Run the example with Node 24 and the sample component</summary>

[Effect 4.2](https://github.com/Effect-TS/effect/releases/tag/effect%404.2.0) includes the UI and test helpers. Their API is unstable, so keep the example aligned with the project's lockfile. To try it separately, run this command in an empty directory and save the three `ImportStatus` files below there. The behavior test needs no browser.

```sh
npm install -D -E --ignore-scripts effect@4.2.1 @effect/vitest@4.2.1 vitest@5.1.1 typescript@7.0.2 @types/node@24.19.5
```

`ImportStatus.ts`

```ts
import { Command, UiSchema } from "effect/ui"
import { Html } from "effect/ui/html"
import { Schema } from "effect"

export const Msg = UiSchema.TaggedEnum({
  Check: {},
  Offline: {},
  Confirmed: { saved: Schema.Number, rejected: Schema.Number }
})

export class Lookup extends Command.Service<Lookup>()(
  "import/Lookup", { args: { id: Schema.String }, success: Msg }
) {}

export const ImportStatus = Html.component({
  name: "ImportStatus",
  props: Schema.Struct({ id: Schema.String }),
  model: UiSchema.TaggedEnum({
    Unknown: {},
    Unavailable: {},
    Result: { saved: Schema.Number, rejected: Schema.Number }
  }),
  message: Msg
}).make({
  init: () => ({ _tag: "Unknown" }),
  update: {
    Check: ($) => $.run(Lookup.make({ id: $.props.id })),
    Offline: () => ({ _tag: "Unavailable" }),
    Confirmed: (_, { saved, rejected }) => ({ _tag: "Result", saved, rejected })
  },
  view: (h, model) => {
    if (h.isRunning(Lookup)) {
      return h.output.attr("aria-busy", "true").children("Checking…")
    }
    if (model._tag === "Result") {
      return h.output.children(
        h.span.attr("data-testid", "saved-count").children(String(model.saved)),
        " saved, ",
        h.span.attr("data-testid", "rejected-count").children(String(model.rejected)),
        " rejected"
      )
    }
    const retry = model._tag === "Unavailable"
    return h.div.children(
      retry
        ? h.p.attr("role", "alert").children("Offline")
        : h.output.children("Import status unknown"),
      h.button.on("click", Msg.Check()).children(retry ? "Retry" : "Check status")
    )
  }
})
```

</details>

`ImportStatus.cases.ts`

```ts
import { Case } from "effect/ui/testing"
import { Effect } from "effect"
import { ImportStatus, Lookup, Msg } from "./ImportStatus"

const props = { id: "batch-7" }
const pending = Lookup.toLayer(() => Effect.never)

function lookup(failFirst: boolean) {
  return Lookup.toLayer(({ id }) => Effect.gen(function* () {
    if (id !== "batch-7") return yield* Effect.die(new Error("Unexpected batch: " + id))
    if (failFirst) {
      failFirst = false
      return Msg.Offline()
    }
    yield* Effect.sleep("1 second")
    return Msg.Confirmed({ saved: 10, rejected: 2 })
  }))
}

export function importCases() {
  return Case.make(ImportStatus, {
    unknown: { props, layer: lookup(true) },
    checking: { props, messages: [Msg.Check()], layer: pending },
    offline: { props, model: { _tag: "Unavailable" }, layer: lookup(false) },
    partial: { props, model: { _tag: "Result", saved: 10, rejected: 2 }, layer: pending }
  } as const)
}
```

Each call to `importCases()` creates fresh lookup state. Start the recovery test from `unknown` so the real interaction has to reach the error. Use `checking` to hold a pending command open for visual review. Closing its scope interrupts the wait.

## Check behavior without launching a browser

The component has just one action at a time. Locate it by button role with a nonempty accessible name. In a larger view, narrow the search to the relevant record or action. The two counters look alike and their labels may be translated, so the example uses stable test IDs to find the rendered numbers. The expected values come from the batch, and swapping them must fail.

`ImportStatus.play.test.ts`

```ts
import { HtmlLocator, HtmlPlay } from "effect/ui/html/testing"
import { Locator, TestHost } from "effect/ui/testing"
import { it } from "@effect/vitest"
import { Effect } from "effect"
import { TestClock } from "effect/testing"
import { importCases } from "./ImportStatus.cases"

const action = HtmlLocator.role("button", { name: /\S/ })
const saved = Locator.attr("data-testid", "saved-count")
const rejected = Locator.attr("data-testid", "rejected-count")

it.layer(TestHost.layer(), { buildPerTest: true })("Import status", (it) => {
  it.effect("recover from a failed lookup and show counts only after confirmation", () =>
    Effect.gen(function* () {
      const play = yield* HtmlPlay.fromCase(importCases().unknown)
      yield* play.click(action)
      yield* play.expect(HtmlLocator.role("alert")).toHaveText(/\S/)

      yield* play.click(action)
      yield* play.expect(HtmlLocator.role("status")).toHaveAttribute("aria-busy", "true")
      yield* play.expect(saved).toBeAbsent()
      yield* play.expect(rejected).toBeAbsent()

      yield* TestClock.adjust("1 second")
      yield* play.expect(saved).toHaveText("10")
      yield* play.expect(rejected).toHaveText("2")
      yield* play.expect(HtmlLocator.role("alert")).toBeAbsent()
    }))
})
```

```sh
npx tsc --noEmit --strict --exactOptionalPropertyTypes --types node --target es2023 --module esnext --moduleResolution bundler *.ts
npx vitest run ImportStatus.play.test.ts
```

Try changing “Retry” to “Try again” or adding a layout wrapper. The test should still pass. Then swap the saved and rejected values in the view. It should fail. Restore the values and rerun. The test checks for an accessible alert and busy state. It leaves the clarity of the wording and the layout to review.

## Render previews on demand

For a copy or design change, inspect the affected cases. Keep this preview entry point out of the production build. Use the application's own styles and fonts when reviewing a real screen. A dedicated [visual comparison](../profiles/web-services.md#visual-review-and-exact-expectations) only earns its place when a specific visual detail must remain stable.

<details>
<summary>Render four states in two themes with one headless browser</summary>

Install the optional browser tools and save the two additional files below in the same directory.

```sh
npm install -D -E --ignore-scripts playwright@1.65.0 esbuild@0.28.2
npx playwright install --only-shell chromium
```

Reuse a browser process and the compiled bundle. Give each case its own mount and scope. [BrowserCase.mount](https://github.com/Effect-TS/effect/blob/97bb35b0d030a3423dd7ddb3517adfe7a1e4592b/packages/effect/src/ui/html/testing/BrowserCase.ts) waits for the DOM commit. A command can still be running. Wait for the expected state and assets, capture while the scope is open, then dispose before the next case. Use a fresh context when storage, cookies or other browser state can leak between cases.

`gallery.ts`

```ts
import { BrowserCase } from "effect/ui/html/testing"
import { Effect } from "effect"
import { importCases } from "./ImportStatus.cases"

export async function renderCases(root: HTMLElement, capture: (name: string) => Promise<void>) {
  for (const entry of Object.values(importCases())) {
    await Effect.runPromise(Effect.scoped(Effect.gen(function* () {
      yield* BrowserCase.mount(entry, root)
      yield* Effect.promise(() => document.fonts.ready)
      yield* Effect.promise(() => capture(entry.name))
    })))
  }
}
```

`review.mjs`

```js
import { build } from "esbuild"
import { chromium } from "playwright"

const bundle = await build({
  entryPoints: ["gallery.ts"], bundle: true, write: false, globalName: "gallery"
})
const browser = await chromium.launch()
try {
  const page = await browser.newPage({ viewport: { width: 340, height: 120 } })
  await page.setContent(`<!doctype html><style>
    html { color-scheme: light dark; font: 16px system-ui }
    output { display: block; margin-bottom: 8px }
    button { font: inherit }
  </style><main></main>`)
  await page.addScriptTag({ content: bundle.outputFiles[0].text })
  await page.exposeFunction("capture", async name => {
    await page.screenshot({ path: `previews/${name}.png`, animations: "disabled" })
  })
  for (const colorScheme of ["light", "dark"]) {
    await page.emulateMedia({ colorScheme })
    await page.evaluate(theme => gallery.renderCases(
      document.querySelector("main"),
      name => capture(theme + "-" + name.replace("/", "-"))
    ), colorScheme)
  }
} finally {
  await browser.close()
}
```

Run `node review.mjs` and inspect the images in `previews/`. The command creates disposable review images. It makes no judgment about their appearance. Keep previews out of version control.

</details>

## Measure the feedback loop

Time the focused test from process start. Measure optional rendering separately, counting four cases in two themes as eight previews. For a representative visual change also count how many unrelated tests and baselines needed editing. Recheck the same broken behavior before accepting a speedup. [Suite maintenance and timing](verification.md#keep-the-edit-loop-short)

In the [earlier example](https://github.com/tannerwj/engineering-handbook/blob/71477c131d37493fe6b3da5b0c3dc5a6f7e98f08/guides/effect-ui-testing.md), changing “Retry” to “Try again” broke two tests. Moving the button four pixels failed the screenshot comparison. The revised check survived the copy change and a new layout wrapper. It failed on a broken retry, a wrong batch ID, premature results, swapped counts and a missing result.

On an Apple M4 with Node 24.24.0, the median of five local Vitest runs went from 496 ms for six checks to 481 ms for one recovery test. Most of the time remained in startup. The larger saving came from making visual review optional. The previous Playwright command took a separate 1,029 ms median over five runs. Removing pixel comparisons also means changes in appearance need deliberate review.
