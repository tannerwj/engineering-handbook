# Test a hosted web service

Use these practices for a browser-facing service with deployed environments. Projects using tester-army/e2e use the TypeScript browser adapter.

**User journeys.** tester-army/e2e (`e2e` + `@e2e-dev/web`):
deterministic tests only. Poll/wait for UI state before asserting, and let a
navigation settle before the next step (real network latency exposes races
that local runs hide). Test from the functionality/usability side: what the
user does, what they see, what breaks. Cover happy paths *and* error/empty
states; fix real bugs, don't adjust tests to pass. Scope locators to regions.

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

