# Test a hosted web service

Exercise the behavior a person can observe through the deployed interface. In projects using tester-army/e2e, use the TypeScript browser adapter (`e2e` and `@e2e-dev/web`).

## Choose coverage by stage

- **Development.** Exercise the affected journey, including relevant error and empty states. Scope locators to the region the person uses. Wait for observable state changes. A shared navigation change can warrant a broader sweep across viewports and input methods.
- **Staging.** Use a deployed environment with its own database and resource IDs for platform behavior such as rate limits, routing and propagation. Check the actual target before a data reset and refuse to reset an unverified or production target.
- **Merge and release.** Run the project's required gates and follow the [rules for reusing results](../guides/verification.md#keep-verification-repeatable). Measure where the time goes before reducing coverage. Parallel tests should own their fixtures. Isolate tests that change shared settings or read a shared log.
- **After deployment.** Verify the serving version and exercise a short journey through the changed wiring. For authentication, test sign-in and a denied request. For persistence, write and reopen a synthetic record where authorized. Keep the required health checks.

## Browser security

Apply shared response headers at the common boundary. Check actual success and error responses. Verify that the policy protects the intended content and preserves the integrations the product supports.

| Decision | Check |
| --- | --- |
| HTTPS | Set HSTS on HTTPS hosts ready to enforce it. Confirm every affected subdomain supports HTTPS before adding `includeSubDomains`. Browsers remember the policy after rollback. |
| Scripts and styles | Use a restrictive Content Security Policy. Prefer bundled scripts. Authorize required inline content with hashes or per-response nonces. Exercise a production build with the policy enforced. |
| Embedding and popups | Use CSP `frame-ancestors 'none'` for pages that must never be framed. Allow only approved origins for embeds. Test popup sign-in and payments before enforcing `Cross-Origin-Opener-Policy: same-origin`. |
| Data exposure | Use `Cache-Control: no-store` for sensitive authenticated HTML, `X-Content-Type-Options: nosniff` with correct MIME types and an appropriate referrer policy such as `strict-origin-when-cross-origin`. Restrict unused browser capabilities with `Permissions-Policy`. |

**Sessions.** For a host-only session cookie, use a `__Host-` name, `Path=/`, no `Domain`, `Secure` and `HttpOnly`. Start with `SameSite=Lax` and verify the actual sign-in flow. Sibling hosts can be same-site while having different origins. For cookie-authenticated changes, use the framework's CSRF defenses and verify that an untrusted sibling cannot perform a write. Check the resulting state as well as the response.
