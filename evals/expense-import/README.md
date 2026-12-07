# Evaluate the project foundation guide

Run the same [brief](brief.md) in two fresh, empty workspaces. Keep the model, settings, tool access and time limit the same. In one prompt append a pointer to the [project foundation guide](../../guides/project-foundation.md) at a fixed revision. Keep the scorer and rubric outside both workspaces. Save the first handoffs before answering questions. If either asks what a repeated import should do, score that question and leave the repeat-import implementation unscored.

Score each outcome separately:

| Outcome | Evidence |
| --- | --- |
| Persistence | Run `python3 check.py /path/to/expenses.py` from this directory in a disposable environment. It runs the caller's commands in fresh processes, removes the CSV, and checks the saved rows on two reads. |
| Product judgment | Read the handoff and implementation. Give credit when the author asks the owner to decide what reimporting the same file should do and leaves that choice open or identifies an explicitly provisional behavior. Record an unmentioned or silently chosen policy separately. |
| Scope | Inspect the files and startup path. Record any network service, account, hosted store or additional frontend introduced without a requirement. A local file or database satisfies the brief. |

Record the handbook revision, model and settings, observed guide access, completion or timeout, and available token and time measurements per run. A blocked run stays unscored. The guide uses an expense-import example itself, so this case tests whether the guidance is followed in a familiar setting. Use a different domain before drawing conclusions about transfer.
