# Start with one working journey

Choose one thing a person should be able to finish with the first version. Name the actor, their input, what they can observe afterward, and a failure the design must handle. Put the example beside the project's current requirements. Record assumptions that would change storage, ownership, or the interface if they turned out differently. [arc42 on architecture goals, constraints and quality scenarios](https://arc42.org/overview/)

For example, suppose the first version of an expense tool lets one person import a file locally and reopen their saved expenses. A two-row fixture with amounts of 12 and 8 should reopen with two entries totaling 20. What should happen when the same file is imported twice? The answer determines whether the importer needs a durable identity for each entry. Settle that question before choosing a deduplication scheme.

Build the smallest path through the intended entry point, the domain rule and the storage the promise requires. For the expense tool, run the installed command against a fresh directory, exit, and reopen it in a new process. An in-memory demo would miss a broken save path. Let the first journey determine which pieces to scaffold. A shared account, a hosted database or a web frontend each needs a product reason of its own.

When a choice will constrain future changes, record what forced the decision, the option chosen, its cost and what would justify revisiting it. A local file buys offline use and leaves multi-device editing unresolved. Put the decision where maintainers already look and link the command that exercises the journey from the project's entry-point instructions. [Michael Nygard on architecture decision records](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)
