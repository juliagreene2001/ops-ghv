# Optional local trace practice

**Preparation only — not a live defence segment.** The course explicitly says to present saved evidence rather than run the lab during the ten-minute defence. [Slide 5](defence.pdf) is the presentation artifact. These read-only steps help a member understand its actual trace while the local stores still retain it. Do not start a fault, change a degradation level or recreate a service for this guide.

This lab uses **Grafana 3300** and **Phoenix 6007**, rather than the course's default 3000/6006. Both are local loopback services. The synthetic complaint's prompt and reply are present in local telemetry; keep those content panels out of shared screenshots. The committed receipt and PDF contain metadata only.

## Exact case and time window

| Item | Value |
|---|---|
| Complaint ID | `e5736ee74c844b54929b17a5cd563018` |
| Trace ID | `397dcdc3805f4719c3f86681ffa739dd` |
| Receipt | 10 Dec 2026 **20:39:52.627 CET** / **19:39:52.627 UTC** |
| Routing | **20:39:53.081 CET** / **19:39:53.081 UTC**; 0.455 s from receipt |
| Draft written | **20:40:28.638 CET** / **19:40:28.638 UTC**; LLM source |
| Answer | **20:49:16.517 CET** / **19:49:16.517 UTC**; within original deadline |
| Suggested absolute browser range | **20:39–20:50 CET** / **19:39–19:50 UTC** on 10 Dec 2026 |

The full receipt is [2026-12-10-retention-answer.json](../exercises/evidence/2026-12-10-retention-answer.json). It has eleven Tempo spans and four stage logs. This one case establishes an observed connected path, not population completeness or an unloaded latency benchmark. Background credit work may overlap the answer follow-up.

## Grafana: the full complaint path

1. Open [the saved Tempo search](http://127.0.0.1:3300/explore?schemaVersion=1&panes=%7B%22a%22%3A%7B%22datasource%22%3A%22tempo%22%2C%22queries%22%3A%5B%7B%22refId%22%3A%22A%22%2C%22datasource%22%3A%7B%22type%22%3A%22tempo%22%2C%22uid%22%3A%22tempo%22%7D%2C%22queryType%22%3A%22traceql%22%2C%22query%22%3A%22%7B%20span.complaint.id%20%3D%20%5C%22e5736ee74c844b54929b17a5cd563018%5C%22%20%7D%22%2C%22limit%22%3A20%7D%5D%2C%22range%22%3A%7B%22from%22%3A%222026-12-10T19%3A39%3A00.000Z%22%2C%22to%22%3A%222026-12-10T19%3A50%3A00.000Z%22%7D%7D%7D&orgId=1). Alternatively open [Grafana Explore](http://127.0.0.1:3300/explore), select **Tempo**, use the absolute range above, select the TraceQL query editor and paste:

   ```traceql
   { span.complaint.id = "e5736ee74c844b54929b17a5cd563018" }
   ```

2. Run the query, then open trace `397dcdc3805f4719c3f86681ffa739dd`. The search was checked through the read-only Tempo API on 10 December and returned this exact ID. The link encodes the datasource and absolute time range; the query remains available if a Grafana UI version handles the link differently.
3. Read the timeline: `world → gateway → triage`, then later the agent pickup and drafter, and finally `complaint answered`. The actual span names are `POST`, `POST /complaints`, `queue wait`, `triage`, `triage attempt`, two `messages.create` calls, `agent opens complaint`, a second `POST`, `POST /drafts`, and `complaint answered`.
4. Open the **triage** `messages.create` span: about **453.1 ms**. The drafter's matching LLM call is about **389.9 ms**. The long wait to answer belongs to the complaint workflow; it is not one nine-minute LLM call. Keep content attributes collapsed when preparing shared evidence.
5. The PDF uses three explicitly different zoom windows relative to the root start, so its short spans remain readable. Grafana's native timeline is a different scale; the underlying timestamps are the same.

## Loki: prove the same trace appears in stage logs

In Explore choose **Loki**, switch to **Code**, keep the same absolute range, then run:

```logql
{service_name=~"gateway|triage|drafter|world"} | trace_id="397dcdc3805f4719c3f86681ffa739dd"
```

This read-only query returned **four log records** on 10 December: received, routed, draft written and answered. Expand their metadata to compare `complaint_id`, `trace_id` and `span_id`. Use **Open the trace** beside `trace_id` to return to Tempo. This field is structured metadata, not a high-cardinality stream label. The receipt independently confirms that each log span ID exists in the same trace.

## Phoenix: the two LLM calls

Open [this trace in Phoenix](http://127.0.0.1:6007/projects/UHJvamVjdDox/traces/397dcdc3805f4719c3f86681ffa739dd), or open [Phoenix](http://127.0.0.1:6007), select project **default**, then **Traces**. The exact local project ID `UHJvamVjdDox` was read through GraphQL; the served Phoenix route is `/projects/:projectId/traces/:traceId`. If using the table filter, the supported expression is:

```text
trace_id == '397dcdc3805f4719c3f86681ffa739dd'
```

Use the absolute time range above if the list has a time filter. Open the matching trace, then the two `messages.create` spans. Match their span IDs rather than relying on identical span names:

| Service | Span ID | Phoenix node ID | Duration |
|---|---|---|---:|
| triage | `ad049680e8d1381e` | `U3BhbjozMTc1OA==` | 453.1 ms |
| drafter | `306209b88efb6214` | `U3BhbjozMTg2OA==` | 389.9 ms |

**Phoenix receives the LLM spans only.** The gateway, queue, agent pickup and answer spans are in Tempo. Two Phoenix spans therefore agree with an eleven-span Tempo workflow; two is not an incomplete copy of all eleven in this pipeline. Parent IDs may refer to spans intentionally absent from Phoenix.

The saved verification checked inputs and outputs were present in both local backends, without copying their content into the receipt. For a content-free API check, this query returns only identifiers, names, kind and timing:

```graphql
query {
  projects(first: 2) {
    edges { node {
      name
      trace(traceId: "397dcdc3805f4719c3f86681ffa739dd") {
        traceId
        numSpans
        spans(first: 10) {
          edges { node {
            name spanKind startTime endTime
            context { traceId spanId }
          } }
        }
      }
    } }
  }
}
```

Endpoint: `http://127.0.0.1:6007/graphql`. UI routes and filter syntax were checked against this local Phoenix version's served frontend, and the identifiers against its read-only API; this guide does not claim a separately completed browser walkthrough.

## If the case is no longer available

Raw trace/log retention is configured for one day, with backend cleanup lag, so later lookup can legitimately return no data. Containers may also be stopped. Use the committed metadata receipt, the [PDF](defence.pdf) and the [build manifest](build-manifest.json) rather than changing retention or replaying a fault to recreate this historical result. No expiry sweep or exact-age physical removal is established merely by configuration. Reviewed hand-in evidence is retained separately from raw diagnostics.
