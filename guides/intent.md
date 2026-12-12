# Preserve intent and revise a standard

Find the current requirement, approved example or external contract that settles the behavior. For maintenance, preserve observable behavior outside the requested change. Code and tests tell you what happens today. A bug report or an old proposal can be mistaken about what should happen.

## Decide what to do next

| Situation | Action |
| --- | --- |
| A fact is missing and the project can answer it | Inspect the relevant caller, requirement or saved result. Reproduce conflicting observations on the same version. |
| Several implementations meet the same contract | Choose the simplest one that fits the project. Explain the tradeoff if it constrains a later change. |
| Plausible outcomes differ for users and the requirements leave the choice open or conflict | Show one input and the different results. Recommend an option with its consequence. Ask the owner while the answer can still affect the work. |
| A choice is pending | Continue work common to both outcomes. Keep provisional behavior explicit and defer irreversible changes that depend on the answer. |

Suppose a staff directory must show only current employees. If a former employee appears, trace how the view gets its data. The requirement already settles that case. If someone on leave appears, first check how the company defines “current.” If that's unresolved, ask whether colleagues should be able to find someone on leave. You can still fix the former employee case.

Record an approved product decision and its rationale with the project's requirements when a later maintainer could reasonably reverse it. Link that decision when you [hand off the change](delegation.md). Keep implementation constraints near the code they explain.

## Turn a lesson into a change

Start with a decision that went wrong. What would have changed it?

- A source rule a checker can enforce belongs in the project's tooling.
- A failure involving timing, ownership or saved state needs a regression in the application.
- A product preference stays in that project.
- A judgment that transfers across projects can earn a worked example here. Replace an instruction if the example explains it better. When tooling takes over, remove the manual steps and point to the enforcing check.

Compare the old and proposed guidance on the same task in fresh sessions. Use the model that will do the work. Hold its settings, source snapshot, tools and budget fixed. Keep the solution and scoring criteria out of view. Compare outcomes, unnecessary questions, unrelated changes and cost separately. Try a different domain before generalizing.

The [expense-import trial](../research/2026-12-handbook-landscape.md#expense-import-trial-december-7) illustrates why. All four implementations passed the persistence check. They differed on who decided what a second import should do.

## Leave a note from real work

When guidance helped, caused rework or left two plausible readings, include a brief **Handbook note** in the handoff. Skip it on routine runs.

> I read “verify the total” as checking the calculation in memory. It passed. Reopening the saved file showed the previous total. An example that reopens the file would have led me to the right check.

Keep private examples in the handoff. When the user wants a public record, use the [feedback template](https://github.com/tannerwj/engineering-handbook/issues/new?template=handbook-feedback.md) with a public or synthetic example. Check the intended behavior before adopting a suggestion.
