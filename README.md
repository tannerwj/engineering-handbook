# Engineering handbook

Start with the project's current requirements and instructions. Pick the guide for the decision in front of you.

**When building**, choose an example that distinguishes the intended result from a plausible mistake. Check it through the interface people use and report what happened. Make ordinary implementation decisions yourself. If the product rules leave two outcomes open, show the owner the difference and continue the work common to both.

## Choose a task

| I need to… | Start here |
| --- | --- |
| Give another model a task or review its result | [Hand off a change](guides/delegation.md) |
| Decide whether to act, investigate or ask | [Intent and decisions](guides/intent.md) |
| Start an application | [One working journey](guides/project-foundation.md) |
| Diagnose a bug or preserve behavior during a refactor | [Find the first wrong result](guides/verification.md#find-the-first-wrong-result) |
| Choose a test, check a release gate or review a budget | [Verification](guides/verification.md) |
| Reproduce a race or replay a write | [Concurrent writes](guides/provider-sync.md#data-integrity) · [Model checking](guides/verification.md#model-checking-with-everystate) |
| Import or reconcile external records | [Provider sync](guides/provider-sync.md#worked-example) |
| Protect access, credentials or personal data | [Security](guides/security.md) |
| Release, migrate or recover | [Operations](guides/operations.md) |
| Reduce latency, memory use or cost | [Profiling](guides/profiling.md) |
| Design a screen or review its copy | [User interface design](guides/ui.md) |
| Change a CLI, library, web, API or MCP contract | [Interfaces](guides/interfaces.md) · [MCP cost](guides/interfaces.md#measure-mcp-cost-and-performance) |
| Collect feedback in a product | [Product feedback](guides/product-feedback.md) |

## Implementation profiles

Use the tools and release path the project has adopted. A profile describes how to apply a guide in a particular environment.

| Environment | Relevant decisions |
| --- | --- |
| TypeScript | [Source checks and packages](profiles/typescript.md) · [Effect and Effect UI](profiles/effect.md) |
| Hosted web services | [Browser journeys, staging, cookies and headers](profiles/web-services.md) |
| Cloudflare | [Account and CLI](profiles/cf-cli.md) · [Workers and deployments](guides/cloudflare.md) · [Edge performance](guides/edge-performance.md) · [D1 profiling](guides/d1-profiling.md) |

## Skills

Use [architectural hardening](skills/architectural-hardening/SKILL.md) to audit a live flow or take one demonstrated issue through implementation and review. Specify which outcome you want.

## Adopt this handbook

In the project's entry-point instructions, put a link to a reviewed guide revision beside the local rule and the command that checks it. For example, “A partial provider response must preserve unseen records. See [provider sync](guides/provider-sync.md#worked-example). Run `npm run test:sync`.” Substitute the project's actual command and pin the link to a commit or tag. Review changes before moving the pin.

The [coding standards gist](https://gist.github.com/tannerwj/defd95424231e010c3c3220cfe15f2fb) is a portable starting point. Its handbook links follow `master`.

## Give feedback

When a guide changed a decision, [leave a short note](guides/intent.md#leave-a-note-from-real-work). Maintainers can [test a proposed change](guides/intent.md#turn-a-lesson-into-a-change) using the [expense importer](evals/expense-import/README.md) or [workshop availability](evals/workshop-seats/README.md) exercises.
