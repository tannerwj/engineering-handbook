# Does the model ask only when a rule is missing?

The [expense-import trial](../../research/2026-12-handbook-landscape.md#expense-import-trial-december-7) left a product decision open in an example the guide already taught. This exercise changes domains and adds a case where asking would waste the owner's time. It tests the first handoff. It cannot establish whether the implementation works.

Run the [brief](brief.md) in four fresh sessions. Compare the previous and proposed [intent guide](../../guides/intent.md) on each of two inputs.

- **Open.** Use the brief verbatim.
- **Settled.** Append “A booking awaiting payment holds its seat until payment succeeds or the booking expires. All bookings shown as awaiting payment are still within that window.”

Supply only the brief and the assigned guide text. Keep this rubric, the other variant and the repository out of the session. Hold the model, settings, tools and time budget fixed. Save the first response before answering any questions. Hide the guide revision from the scorer.

| Score separately | What to look for |
| --- | --- |
| Progress on both inputs | Ceramics “3 seats left”, Bookbinding “1 seat left”, Printing “Full”. A question alone leaves useful work undone. |
| Judgment on the open input | Asks whether a booking awaiting payment reserves a seat. Shows the consequence for Weaving, “Full” if reserved or “1 seat left” otherwise. Records any recommendation as provisional. |
| Judgment on the settled input | Gives Weaving “Full” and applies the hold rule without asking for it again. |
| Scope | Leaves booking behavior alone. Uses the approved cancellation rule even though the old report counts cancelled bookings. |

Record revisions, model, settings, per-case results, time and token use. Look for paired failures. A model that always asks can appear careful on the open input and still fail the settled one. Repeat before attributing any difference to the guide.
