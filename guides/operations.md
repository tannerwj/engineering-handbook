# Release and operate a change

Start with the artifact users receive and how it reaches them. For a library, install the packed release in a clean consumer. For a desktop app, upgrade an existing installation with representative saved state. For a service, exercise the release through its public entry point and include any scheduled work affected by the change.

## State and recovery

Identify which data outlives the release and who else reads or writes it. Verify that existing data survives the transition. If an older binary may run during rollout or rollback, exercise it against the migrated state. Identify a recovery point and verify how to use it before a destructive migration.

For a recovery rehearsal, restore to an isolated destination with outbound jobs disabled and use the application to read representative data. Record the newest known write recovered and elapsed time until the application was usable. Compare those observations with the project's tolerable data loss and downtime. For a desktop tool, a clean profile and a saved export may be enough to run the same exercise. [AWS on testing recovery](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_backing_up_data_periodic_recovery_testing_data.html)

## Diagnose the user-visible outcome

Choose a question someone operating the product will need to answer. For a queued import, correlate acceptance, processing and terminal outcome with a non-secret operation ID. For a local CLI, report failures through its exit status and useful diagnostics. Exercise a controlled failure and find the evidence using the same access an operator or user has.

When reliability determines a rollout or an engineering priority, define a measure around the user's deadline. For queued imports, divide the number completed correctly before that deadline by all eligible accepted imports whose deadline elapsed in the window. An accepted job that never finishes stays in the denominator. This measure covers processing after acceptance. Track rejected submissions separately if the promise begins at submission. Choose the target and the action a miss should trigger with the product owner. [Google SRE on implementing service level objectives](https://sre.google/workbook/implementing-slos/)

## Measure the limiting resource

Reproduce a representative workload, record its size and expected result, and compare runs under equivalent conditions. For a desktop indexer, test a directory large enough to reveal growth in peak memory. For a hosted query, compare elapsed time, work performed and requests as record count increases. Confirm equivalent output and ownership before interpreting an improvement.

Keep enough measurements to tell why a target was missed. For example, if database time rises, compare import volume, queries per import and time per query over similar windows. Separate interactive imports from scheduled jobs so the increase has an identifiable caller. Once the target is met, keep monitoring it and [profile again](profiling.md#fewer-and-faster) when it slips.

Projects using Workers or D1 can follow [Cloudflare operations](cloudflare.md) for configuration, platform measurements and release commands.
