# Test UI states directly with Effect

When a screen has several outcomes, give each meaningful state a name and a way to render it directly. Reuse those cases for fast behavior checks, visual review and screenshot comparisons. Test the actions that lead to a state separately.

[Makisuo’s Bark demo](https://x.com/makisuo/status/2132451063848689931) shows 46 light and dark shell renders in 1.32 seconds with Rune and offscreen Metal. Bark’s [fixtures](https://github.com/Makisuo/bark/blob/0598e784c73e7a018137425fe5d3e00f45a30cbe/apps/ui/src/rune/fixture.ts) supply browser state directly. Its [offscreen checks](https://github.com/Makisuo/bark/blob/0598e784c73e7a018137425fe5d3e00f45a30cbe/apps/ui/src/rune/offscreen.ts) can also catch clipped controls and missed taps. The useful shortcut is skipping the navigation needed to reach each screen. Measure full user journeys separately.

## Start with one screen

For an [expense import](ui.md#show-what-actually-happened), losing the submission response leaves the outcome unknown. The next safe action looks up the original batch. A second submission could duplicate expenses.

1. Keep the model, messages, update function and view in the shipping component. Have `update` issue a typed command. Supply the real lookup at the application boundary and a controlled Effect layer in tests.
2. Put named cases beside the component. Start with normal, pending, failed and recovered outcomes. Add variants where the design can break, such as a long filename at the narrowest supported width. Cross cases with themes or sizes only where they affect rendering.
3. Run the affected cases on each edit. For a changed transition, drive the control and check the intermediate and final results. For a layout change, render the same cases with the shipping styles. Keep the [deployed journey](../profiles/web-services.md) for browser input, network and persistence.

| Failure to catch | Smallest useful Effect UI check |
| --- | --- |
| A late reply replaces a newer result | Use `Story` to send messages and settle commands out of order. Use `keepPending` when a command would otherwise block the next message. Check the model and command arguments. |
| Retry sends the wrong command | Click by role and name in an `HtmlScene`. Expect the command and resolve it explicitly. |
| Retry leaves the screen stuck | Run the component with `HtmlPlay.fromCase`, a test layer and a controlled clock. Check the user-visible outcome. |
| The action disappears at a narrow width | Mount the case with `BrowserCase.mount` and compare the pixels. Verify focus and hit testing with real input. |

Use the [Effect UI testing guide](https://ui.effect.website/#testing) and [worked examples](https://github.com/Effect-TS/ui/blob/9a74c8278e18ceea2ef0aa153d1b78fb69a8694a/ai-docs/src/10_ui/50_testing.ts) for the boundary you need. In a project using Effect with another frontend, keep the same named inputs and service layers. Mount the existing component with its own renderer.

## Define the cases once

Use `props` for normal initialization, `model` to start at a known result and `messages` to exercise the real update path. A supplied model discards the result of `init`, including its commands. A seeded result alone cannot tell you whether a user can reach it. [Case semantics](https://github.com/Effect-TS/ui/blob/9a74c8278e18ceea2ef0aa153d1b78fb69a8694a/packages/ui/src/testing/Case.ts)

<details>
<summary>Run the example in a scratch directory with Node 24 and the sample component</summary>

The example uses an [experimental Effect UI snapshot](https://github.com/Effect-TS/ui/blob/9a74c8278e18ceea2ef0aa153d1b78fb69a8694a/README.md#snapshots). In an application, use compatible versions from its lockfile. To try the example separately, run these commands in an empty directory and save the five TypeScript files on this page there.

```sh
curl -fsSL https://pkg.pr.new/Effect-TS/ui/@effect/ui@9a74c82 -o ui.tgz
npm install -D -E --ignore-scripts ./ui.tgz effect@4.2.1 @effect/vitest@4.2.1 vitest@5.1.1 \
  typescript@7.0.2 @types/node@24.19.5 @playwright/test@1.65.0 esbuild@0.28.2
npx playwright install --only-shell chromium
```

`ImportStatus.ts`

```ts
import { Command, UiSchema } from "@effect/ui"
import { Html } from "@effect/ui/html"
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
    if (h.isRunning(Lookup)) return h.output.children("Checking…")
    if (model._tag === "Result") {
      return h.output.children(`${model.saved} saved, ${model.rejected} rejected`)
    }
    const retry = model._tag === "Unavailable"
    return h.div.children(
      h.output.children(retry ? "Offline" : "Import status unknown"),
      h.button.on("click", Msg.Check()).children(retry ? "Retry" : "Check status")
    )
  }
})
```

</details>

`ImportStatus.cases.ts`

```ts
import { Case } from "@effect/ui/testing"
import { Effect } from "effect"
import { ImportStatus, Lookup, Msg } from "./ImportStatus"

const props = { id: "batch-7" }
const pending = Lookup.toLayer(() => Effect.never)
const recover = Lookup.toLayer(({ id }) => {
  if (id !== "batch-7") return Effect.die(new Error("Unexpected batch: " + id))
  return Effect.sleep("1 second").pipe(Effect.as(Msg.Confirmed({ saved: 10, rejected: 2 })))
})

export const cases = Case.make(ImportStatus, {
  unknown: { props, layer: Lookup.toLayer(() => Effect.succeed(Msg.Offline())) },
  checking: { props, messages: [Msg.Check()], layer: pending },
  offline: { props, model: { _tag: "Unavailable" }, layer: recover },
  partial: { props, model: { _tag: "Result", saved: 10, rejected: 2 }, layer: pending }
} as const)
```

The checking case sends the real message and holds the command open with `Effect.never`. The view derives progress from `h.isRunning(Lookup)`. Closing the case scope interrupts the pending work. Keep mutable test data local to each mount.

## Check behavior without launching a browser

Write expectations from the product requirement. The retry must look up the original batch and show counts only after confirmation. Advance the test clock to deliver the reply without waiting a real second.

`ImportStatus.play.test.ts`

```ts
import { HtmlLocator, HtmlPlay } from "@effect/ui/html/testing"
import { TestHost } from "@effect/ui/testing"
import { it } from "@effect/vitest"
import { Effect, Record } from "effect"
import { TestClock } from "effect/testing"
import { cases } from "./ImportStatus.cases"

const status = HtmlLocator.role("status")
const expected = {
  unknown: "Import status unknown",
  checking: "Checking…",
  offline: "Offline",
  partial: "10 saved, 2 rejected"
} satisfies Record<keyof typeof cases, string>

it.layer(TestHost.layer(), { buildPerTest: true })("Import status", (it) => {
  for (const key of Record.keys(cases)) {
    it.effect(key, () => Effect.gen(function* () {
      const play = yield* HtmlPlay.fromCase(cases[key])
      yield* play.expect(status).toHaveText(expected[key])
    }))
  }

  it.effect("a failed check offers a retry", () => Effect.gen(function* () {
    const play = yield* HtmlPlay.fromCase(cases.unknown)
    yield* play.click(HtmlLocator.role("button", { name: "Check status" }))
    yield* play.expect(HtmlLocator.role("button", { name: "Retry" })).toExist()
  }))

  it.effect("retry shows counts only after confirmation", () => Effect.gen(function* () {
    const play = yield* HtmlPlay.fromCase(cases.offline)
    yield* play.click(HtmlLocator.role("button", { name: "Retry" }))
    yield* play.expect(status).toHaveText("Checking…")
    yield* play.expect(HtmlLocator.role("button")).toBeAbsent()
    yield* TestClock.adjust("1 second")
    yield* play.expect(status).toHaveText("10 saved, 2 rejected")
  }))
})
```

Run `npx vitest run ImportStatus.play.test.ts` for four named states and two transitions. Temporarily show the final counts while the lookup is pending. Both the checking case and the retry test should fail. Restore the waiting label. When adding a visible state, add its case in the same change. The typed expectation table requires a label for every case.

## Render the same cases in one browser

Reuse a browser process and the compiled bundle. Give each case its own mount and scope. [BrowserCase.mount](https://github.com/Effect-TS/ui/blob/9a74c8278e18ceea2ef0aa153d1b78fb69a8694a/packages/ui/src/html/testing/BrowserCase.ts) waits for the DOM commit. A command can still be running. Wait for the expected state and assets, capture while the scope is open, then dispose before the next case. Use a fresh context when storage, cookies or other browser state can leak between cases.

`gallery.ts`

```ts
import { BrowserCase } from "@effect/ui/html/testing"
import { Effect } from "effect"
import { cases } from "./ImportStatus.cases"

export async function renderCases(root: HTMLElement, capture: (name: string) => Promise<void>) {
  for (const entry of Object.values(cases)) {
    await Effect.runPromise(Effect.scoped(Effect.gen(function* () {
      yield* BrowserCase.mount(entry, root)
      yield* Effect.promise(() => document.fonts.ready)
      yield* Effect.promise(() => capture(entry.name))
    })))
  }
}
```

<details>
<summary>Compare eight screenshots with Playwright and run the complete example</summary>

Keep this entry point out of the production build. This small example supplies its own styles. In an application, load the actual styles, fonts and theme provider. Pin the browser, OS image, viewport, scale and any time-dependent content for [repeatable screenshots](https://playwright.dev/docs/test-snapshots).

`ImportStatus.visual.spec.ts`

```ts
import { expect, test } from "@playwright/test"
import { build } from "esbuild"

declare const gallery: typeof import("./gallery")
declare function capture(name: string): Promise<void>

test.use({ viewport: { width: 340, height: 96 }, deviceScaleFactor: 1 })

test("import status in both themes", async ({ page }) => {
  const bundle = await build({
    entryPoints: ["gallery.ts"], bundle: true, write: false, globalName: "gallery"
  })
  await page.setContent(`<!doctype html><style>
    html { color-scheme: light dark; font: 16px system-ui }
    output { display: block; margin-bottom: 8px }
    button { font: inherit }
  </style><main></main>`)
  await page.addScriptTag({ content: bundle.outputFiles[0].text })
  const seen = new Set<string>()
  await page.exposeFunction("capture", async (name: string) => {
    await expect(page.getByRole("status")).toBeVisible()
    expect(await page.screenshot({ animations: "disabled" })).toMatchSnapshot(name + ".png")
    seen.add(name)
  })
  const start = performance.now()
  for (const colorScheme of ["light", "dark"] as const) {
    await page.emulateMedia({ colorScheme })
    await page.evaluate(theme => gallery.renderCases(
      document.querySelector("main")!,
      name => capture(theme + "-" + name.replace("/", "-"))
    ), colorScheme)
  }
  expect(seen.size).toBe(8)
  console.log("Eight captures and comparisons took", Math.round(performance.now() - start), "ms")
})
```

For the first local run, use `npx playwright test ImportStatus.visual.spec.ts --update-snapshots=missing`. Inspect the four cases in each theme before accepting the images. Run these checks against the reviewed baselines.

```sh
npx tsc --noEmit --strict --exactOptionalPropertyTypes --types node --target es2023 --module esnext --moduleResolution bundler *.ts
npx vitest run ImportStatus.play.test.ts
npx playwright test ImportStatus.visual.spec.ts --update-snapshots=none
```

Temporarily add `margin-left: 40px` to the button style. Expect a visual diff even though the labels still match. Revert the change. Keep the expected, actual and diff images on failure. Require review for baseline changes.

</details>

## Measure the feedback loop

Record the command, machine, renderer, case count and variants. Time the full command from process start and the repeated render-and-compare loop with the host already running. Report the median of several comparable runs for each. Count four states in two themes as eight captures. Count the two transition tests separately.

For example, across five local runs on an Apple M4 with macOS 26.6.2 and Node 24.24.0, the six Vitest checks took 494 ms including startup. The Playwright command took 1,021 ms. Its timed loop took 269 ms to mount, capture and compare eight 340 × 96 images in headless Chromium 158. These are medians for this small component. Most of the browser command ran outside the loop, so measure launch, bundling and teardown first.

If startup dominates, reuse the build or keep a worker warm. If setup dominates, look for repeated navigation or real waits. Check the same failures still surface before accepting a speedup. Set a local budget from those measurements and keep the project's [required gates](verification.md#keep-verification-repeatable).
