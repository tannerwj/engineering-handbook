# Test a hosted web service

Use these practices for a browser-facing service with deployed environments. Projects using tester-army/e2e use the TypeScript browser adapter.

## Choose what a browser test observes

Start with a task that depends on the browser, such as keyboard navigation, a file download, focus after an error or a deep link. Use [the smallest useful boundary](../guides/verification.md#choose-the-smallest-useful-boundary) for the rest. A single journey can cover wiring while focused tests handle the combinations of domain rules.

**Locate the action.** Scope to the relevant region or record and use the control's role, label or accessible name. Prefer a stable part of the name when the surrounding copy varies. For repeated or localized controls, use a stable identifier for the record or a narrow test ID when semantics alone are ambiguous. Require a unique match. Picking the first result can quietly target a different photo after a sort. Centralize any shared locator. [Playwright locators](https://playwright.dev/docs/locators)

**Assert the result.** A locator helps reach a control. It rarely needs a second assertion that repeats its label. Verify the actual effect, such as a reopened selection, a usable download or an error the user can recover from. Preserve checks for meaningful accessible names, roles, focus and keyboard operation where those are the requirement. A test ID alone proves none of them. [Testing Library principles](https://testing-library.com/docs/guiding-principles/)

### Testing gallery delivery

Suppose the gallery promises a download of the selected originals. Seed a private gallery with three distinguishable files. Give two files a similar name and store their known original bytes separately from their previews.

| Brittle check | Failure worth catching | How to check it |
| --- | --- | --- |
| The selected tile has a particular class and border color | The wrong photos stay selected | Select A and B, deselect A, then verify only B remains selected through the controls' checked or pressed states when selection feedback is the requirement. |
| The toolbar is exactly 64 pixels high | A narrow layout hides Download behind the toolbar | Use the affected viewport and activate Download with ordinary input. A forced click can hide an obstruction. |
| The button text and success toast match two exact sentences | A download is empty, includes A or C, or substitutes a preview | Start listening for the download before activating the action. Open the resulting archive. Verify exactly one entry with B's original contents using the independent fixture. |
| The client sets a private permission flag | A revoked link still serves an original | Exercise the file request at the server boundary after revocation. A hidden button can coexist with a working URL. |

For the archive regression, one journey can select and download. Try renaming Download to “Get your photos” and moving the toolbar. The same test should pass. Then serve a preview under the correct filename. The test should fail even if the server reports success. Check original bytes only when delivery promises unchanged files. If the product transforms images, verify the promised properties of the result instead.

### Visual review and exact expectations

Generate previews on demand for design work. Keep image comparisons opt-in and limited to a named visual promise, such as the crop in a delivered print preview. Use a stable fixture, a small region, controlled fonts and viewport, and a reviewed baseline. Avoid multiplying every state by every theme and viewport as a release gate. For an intentional change, review the affected diff and explain why the expected image changed. [Playwright visual comparisons](https://playwright.dev/docs/test-snapshots)

When the requirement specifies a minimum target size, check the limit at the relevant viewport. When it specifies an exact export size, inspect the delivered file. When wording itself was approved, protect that copy in one content check. Ordinary redesigns and rephrasing should require no changes to unrelated behavior tests.

## Run journeys where they earn their cost

For tester-army/e2e (`e2e` + `@e2e-dev/web`) and other browser runners, wait for a meaningful state, navigation or download event. Use deterministic fixtures. Reproduce errors and empty states directly in a component when possible. Keep browser coverage for failures that depend on the actual browser or deployed platform.

**Staging on the real platform.** Local dev misses rate limiters, real
latency, propagation and platform quirks. Run the E2E suite against a deployed
staging environment with its own database and its own resource IDs. Any
"reset data" step refuses to run against anything but staging.

**Gates are fast or they get skipped.** Keep the pre-deploy gates to a few
minutes and measure where the time goes before cutting anything. Run
independent checks side by side (each typecheck project, lint, unit tests,
scans). Run E2E files in parallel: every file owns the tenants and fixtures it
writes, and the few files that change install-wide state or compare a shared
log run one at a time on their own app instance alongside. Test-side data
setup goes through the app's own database binding, never a second process on
the same file. Built-in waits (deadlines, pacing, expiries) get a knob that
only the test environment sets and that can only lower the production value.

**Choose coverage by stage.** During development, run the journeys and viewport or accessibility checks that exercise the change. A shared navigation change can warrant a broad sweep. Run the project's full required suite at its documented merge or release gate, including staging checks that depend on the deployed platform. A later gate can reuse the result when the relevant source, dependencies, configuration, toolchain and target environment match. Include untracked build inputs and files embedded in the app, such as prompt Markdown. [Verification evidence](../guides/verification.md#keep-verification-repeatable)

**Smoke the deployed change.** Verify the serving version and exercise a short journey through the wiring that changed. After an auth change, try an actual sign-in and a denied request. After a persistence change, write and reopen a synthetic record. Keep the project's required health checks. Broader production sweeps can run when a rollout or diagnosis calls for them.

## Browser security

**Response headers.** Every public worker/site sends on all responses:
- `Strict-Transport-Security: max-age=31536000; includeSubDomains`
- `X-Content-Type-Options: nosniff`
- `Referrer-Policy: strict-origin-when-cross-origin`
- Clickjacking defense: `X-Frame-Options: DENY` or CSP `frame-ancestors 'none'`
- `Permissions-Policy` denying what the app doesn't use, and
  `Cross-Origin-Opener-Policy: same-origin`
- A real `Content-Security-Policy` when serving HTML with scripts: no inline
  script or style. Wire behavior through `data-*` attributes and a bundled
  script; frameworks that inject inline scripts need nonces, not
  `'unsafe-inline'`.
- `Cache-Control: no-store` on authenticated HTML.

Apply headers at the common response boundary and verify successful and error responses.

**Sessions.** Cookies use the `__Host-` prefix, `HttpOnly`, `Secure`,
`SameSite=Lax`. SameSite treats sibling subdomains as same-site, so every
cookie-authenticated state change also checks `Sec-Fetch-Site` (fallback:
`Origin`) against the app's own origin.

