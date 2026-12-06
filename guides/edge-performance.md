# Measure Worker and Durable Object performance

Pick the tool that measures the resource you want to improve. Start with one operation, a representative fixture and a result you can check. Keep its input, credentials, cache state and answer fixed when comparing builds. Record the serving version, client location and UTC window so you can find the same traffic again.

| Question | First measurement | Decision it supports |
| --- | --- | --- |
| Which SQL deserves attention? | Rank D1 Query Insights by executions, total duration and rows read. For Durable Object SQLite, collect statements and cursor rows read/written in the handler. | Replay the highest-cost shape with its bindings and inspect the plan. Compare both storage work and the deployed operation. [D1 procedure](d1-profiling.md) |
| Where does a slow request spend time? | Client elapsed time, Worker invocation CPU and wall time, then the native trace of an affected request | Locate a slow dependency or an expensive handler. Report matched event counts and sampling. [Request attribution](cloudflare.md#attribute-a-slow-request-before-changing-code) |
| Which functions compute or allocate? | A local Workers inspector capture for a repeatable fixture, then a deployed CPU or heap profile on the active instance | Decide which function to change and whether the saving survives deployment. |
| Did initialization get more expensive? | A startup CPU profile and compressed bundle size from the release build | Identify module-level work that can move out of startup. |
| At what offered rate does latency rise or work go unserved? | A k6 constant-arrival-rate test with checked results and a fixed pool of virtual users | Compare latency, completions and dropped starts at the same offered rate. |

## Follow one slow invocation

In Workers Observability, select the route, serving version and UTC window from the client run. Inspect failures as well as successes. For a successful-request latency distribution, filter to successful invocation events and keep its count with its percentiles. On this API, the calculations used for an edge service were count, average and p95 on `$workers.cpuTimeMs` and `$workers.wallTimeMs`. The project-pinned CLI can replay a saved query with `cf o11y telemetry query --body @query.json`.

Follow a matching trace ID into its native spans. On a graph read, the Durable Object subrequest enclosed the RPC session and call. An 11 ms subrequest containing a 10 ms RPC contributes 11 ms to that part of the request. Check where the object handler itself spends time when that interval grows. Outer Worker CPU alone cannot explain the object's CPU or time spent waiting. Compare percentiles from different populations independently. [Native spans and attributes](https://developers.cloudflare.com/workers/observability/traces/spans-and-attributes/)

For instance-level timing, follow a sampled request from its HTTP path into the matching object invocation. In one RPC-based service, the invocation carried a Durable Object ID, a class entrypoint and the event type `jsrpc`. Query those instance IDs, entrypoint and serving version during the same interval as the load test. Keep separate counts for HTTP and object invocations. On sampled traces, verify the parent span and the object ID to pair an individual call with its handler.

## Capture CPU, allocations or startup

**Repeatable local workload.** Start the application's normal development Worker on loopback, for example with the checkout's pinned `cf dev`. Open the Worker inspector URL printed by the dev server. In DevTools, record CPU in Performance, or select Allocation sampling in Memory. Warm the fixture before recording, run a fixed number of checked requests, stop, and save the profile. Capture CPU and allocations in separate passes. For automation the Chrome DevTools Protocol exposes `Profiler.start`/`stop` and `HeapProfiler.startSampling`/`stopSampling`. Record the sampling interval, whether collected objects were included, operation count, and total sampled bytes as well as hot frames. A decrease in one frame can be offset by allocations in its caller. To investigate retained memory, compare heap snapshots at equivalent quiescent points. [CPU profiler](https://chromedevtools.github.io/devtools-protocol/tot/Profiler/) · [Heap profiler](https://chromedevtools.github.io/devtools-protocol/tot/HeapProfiler/)

**Active deployment.** Verify the version serving the test request. Exercise the same object before and throughout the capture. For a Durable Object, get its namespace from the owning Worker and its instance ID from a matching trace. Use the checkout's pinned cf CLI. With an npm project and Go installed, this captures and reads a five-second allocation profile. Set the four IDs in your shell first. For CPU, use `--profile-type cpu` and a separate output file. For a stateless Worker omit the two object-specific flags.

```sh
mkdir -p .local/profiles
npm exec -- cf workers versions profile "$VERSION_ID" --worker-id "$WORKER_ID" \
  --namespace-id "$NAMESPACE_ID" --actor-id "$ACTOR_ID" \
  --profile-type heap --duration-ms 5000 > .local/profiles/object-heap.pprof &&
  go tool pprof -top .local/profiles/object-heap.pprof
```

On error 10393, check the immutable Worker ID, serving version, object identity and overlapping traffic before retrying. On one service the immutable ID resolved the error. On Edge Graph, both builds returned 10393 during thousands of checked walks on the verified instance. Record the missing capture. Invocation metrics and traces can still answer the latency question. Function-level deployed allocations remain unknown. [Deployed profiling](https://developers.cloudflare.com/workers/observability/profiling-in-production/)

**Startup only.** Build the target release using the project's normal build path. With its Build Output present, run the following from the checkout. Compare compressed size and startup samples across equivalent builds. Seven captures of a small Worker produced only one or two samples each, too few to rank functions. For a slow first request also measure the real request with cold data and connections.

```sh
mkdir -p .local/profiles
npm exec -- cf workers check --prebuilt --outfile .local/profiles/startup.cpuprofile
```

## Test an offered rate

Use a staging fixture. One k6 iteration should represent a named operation. If an iteration includes a commit and a read-back, report both logical operations and HTTP requests. Check ordered results, revision and relevant work counters. A status-only check will pass a fast, incorrect response. Give failed checks a threshold so the process exits unsuccessfully.

This small example measures a read-only endpoint serving a fixed JSON page. Save it as `page.js`. Set `PAGE_URL` to the fixture URL, `EXPECT_REVISION` to its numeric revision and `EXPECT_IDS` to its ordered IDs as a JSON array. Adapt the two result fields to your API. Verify the serving version before each wave.

```js
import http from "k6/http";
import { check } from "k6";

const expected = JSON.parse(__ENV.EXPECT_IDS);
const revision = Number(__ENV.EXPECT_REVISION);
export const options = {
  scenarios: { page: {
    executor: "constant-arrival-rate", rate: Number(__ENV.RATE || 10),
    timeUnit: "1s", duration: "10s", preAllocatedVUs: Number(__ENV.VUS || 20),
  } },
  thresholds: {
    checks: ["rate==1"], http_req_failed: ["rate==0"], dropped_iterations: ["count==0"],
  },
  summaryTrendStats: ["med", "p(95)", "p(99)", "max"],
};

export default function () {
  const res = http.get(__ENV.PAGE_URL, { redirects: 0, timeout: "5s" });
  let correct = false;
  try {
    if (res.status === 200) {
      const page = res.json();
      correct = page.revision === revision && JSON.stringify(page.ids) === JSON.stringify(expected);
    }
  } finally {
    check(res, { "correct revision and ordered IDs": () => correct });
  }
}
```

Run `k6 run page.js`. Warm the route, then step up the offered rate. Record wave length, pool size, schedule drops, HTTP failures, incorrect answers, completions and HTTP p50/p95/p99. k6 tracks connection setup separately. A dropped iteration could not acquire a free virtual user and never reached the service. If drops appear, check generator CPU and network headroom, repeat at the same rate with a larger preallocated pool, and compare server wall time. Keep profiling off the load-generator machine during timed comparisons. A short burst establishes a result for its duration. Repeat near the latency rise for longer and with the real read/write mix before setting a capacity target. [k6 arrival-rate pool sizing](https://grafana.com/docs/k6/latest/using-k6/scenarios/concepts/arrival-rate-vu-allocation/) · [k6 HTTP metrics](https://grafana.com/docs/k6/latest/using-k6/metrics/reference/)

### Test a hot tenant and a cache

To test whether a single tenant limits throughput, seed several independent tenants with the same data. Offer the same **total** arrival rate to one tenant and then round-robin across all of them. Repeat in reverse order. Compare all completed results, dropped starts and handler time for the measured instances. A faster many-tenant run shows the benefit of distributing independent work. Sharding a single tenant also has to preserve that tenant’s consistency rules.

For a cache invalidated by writes, count how often the full query repeats **within the same committed revision**. Record the revision returned by each read. Subtract the number of distinct (tenant, revision, query) tuples from the number of completed reads. Divide by completed reads to estimate the fraction an initially empty, unbounded cache could serve during that wave. Concurrent reads can finish out of order, so grouping by client completion time can assign a query to the wrong revision. Compare that estimate with measured bounded-cache hits. Include rotating keys, popular keys and a repeat-only control at the same write frequency when comparing locality. Check immediate revocation, failed and replayed writes, stale results and budget errors alongside hits.

## Decide what to keep

An earlier graph optimization skipped redundant secondary-index updates when replacing an identical vertex. The deployment still advanced the revision and recorded the receipt and change. Rows written fell from 85 to 4. Client p95 went from 106 to 114 ms across 20 measured rounds per version. The demonstrated gain was lower write volume. A latency claim would need its own evidence. [D1 replay and release decisions](d1-profiling.md#decide-what-to-ship)

A staging graph contained 1,001 vertices and 21,150 edges. Each two-hop walk examined 420 edges and returned the same 39 ordered endpoints. Replacing bounded result arrays with a streaming cursor also preserved the exact expansion-budget errors. Three local allocation captures per build gave medians of 45.2 and 45.4 MiB per 1,000 walks. At 400 walks/s from one workstation through LAX, 12-second waves with 400 virtual users showed a materially different tail.

| Build in run order | HTTP p95 | Dropped starts | Outer Worker wall p95 in a matching eight-second window |
| --- | ---: | ---: | ---: |
| Released | 351 ms | 0 | 219 ms |
| Streaming | 973 ms | 183 | 887 ms |
| Streaming, repeat | 861 ms | 107 | 737 ms |
| Released, restored | 306 ms | 0 | 203 ms |

Outer Worker CPU p95 stayed at 5–7 ms. The first runs shared the workstation with some local profiling. The candidate repeat and restored baseline ran after local profiling finished. Restoring the baseline reproduced its lower latency. That supported keeping bounded materialization for walks and retaining streaming for shortest paths that can stop on the first match. The measurements locate a request-level regression, while the deployed function responsible remains unidentified.
