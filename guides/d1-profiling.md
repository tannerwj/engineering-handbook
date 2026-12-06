# Profile a D1 workload

Start with a user operation and a measurable question. A page may issue many cheap statements, and an infrequent write may dominate rows written. Name the resource you want to reduce and the behavior you must preserve.

## Find the work

Use the [project’s verified account and CLI](../profiles/cf-cli.md). For a D1-backed app, rank one database over a stated interval by executions, total duration and rows read. In a checkout with a pinned cf CLI, the query below returns one ranking. Repeat it with `duration` and `rows_read`. Inspect write-heavy operations separately using rows written. Query Insights estimates are sampled and can include failed statements. Keep SQL literals, bindings and tenant identifiers out of shared reports. [D1 query analytics](https://developers.cloudflare.com/d1/observability/find-expensive-queries/)

```sh
npm exec -- cf d1 insights queries --database-id "$DB_ID" \
  --since "$START_UTC" --until "$END_UTC" --order-by executions --limit 20
```

Map the expensive statements back to routes or jobs. If production uses SQLite inside Durable Objects, rank its operations from Worker telemetry and collect cursor counters there. A hosted D1 replay of the same SQL answers a narrower storage-engine question. Label the backend and separate synthetic traffic from customer traffic.

## Replay one change

1. Capture the SQL and bound parameters issued by the shipping handler for a synthetic request. Include authorization, metadata, secondary indexes, triggers, receipts and cleanup where relevant. For a whole-app audit, instrument storage call sites and record the parameterized SQL shapes each site exercises. One call site can generate several shapes.
2. Build independent baseline and candidate fixtures on the same disposable staging primary. Match schema, indexes, row counts, key skew and starting revision. Exercise repeated and distinct keys, empty results, first and continuation pages, and both sides of batch or retention boundaries. For writes, restore the initial state between versions.
3. Run `EXPLAIN QUERY PLAN` with the actual bindings. Look for indexed searches, covering indexes, scans and temporary sorting. Then execute the statement and record rows returned, rows read, rows written and `meta.timings.sql_duration_ms` when supplied. A plan explains the access path. Counters show how much work that path did for the fixture. [SQLite plan guide](https://sqlite.org/eqp.html) · [D1 result metadata](https://developers.cloudflare.com/d1/worker-api/return-object/)
4. Check the full ordered result, revision and persisted state before comparing costs. Include a retry, a failure after an earlier valid write, and an access check on a warmed cache. Replay committed statements on D1. Exercise rollback through the application's real transaction boundary. When a live cursor stops early, compare its consumed prefix and measure its live reads separately from a fully materialized replay.
5. Warm each version consistently, alternate cases, and report the sample count and percentiles. Sum SQL times for each logical operation before computing its distribution. For overlapping binding calls, measure the union of their elapsed intervals. Keep an unchanged route as a control. Record the served version, client location, database colo, primary or replica, and workload. Delete the disposable database by its verified ID. [Trace a slow request](cloudflare.md#attribute-a-slow-request-before-changing-code)

For example, put the following entry in a JSON batch file. Adapt it to the application's schema and use synthetic values. Run the corresponding SELECT on the same fixture to collect the result and counters.

```json
[{"sql":"EXPLAIN QUERY PLAN SELECT id FROM edges WHERE src=? AND type=? ORDER BY dst,id LIMIT ?","params":["hub","USES",50]}]
```

```sh
npm exec -- cf d1 query "$PROFILE_DB_ID" --batch @plan.json
```

## Decide what to ship

In one 40-edge insert, batching reduced SQL statements from 48 to 7, increased reads from 86 to 124 and left writes at 204. A repeated 50-edge page fell from 52 SQL reads to zero and still took about 70 ms over HTTPS from the test client. For the insert, measure mutation throughput under mixed load. For the page, trace the remaining network and Worker time. Preserve a deterministic regression check for the saved work or correctness boundary, and report latency separately for cache hits, misses and cold starts.
