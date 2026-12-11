# Observability dashboard

Open **Complaint platform: observability** in Grafana's **Lab** folder (`/d/platform-observability`; default `http://127.0.0.1:3000`; override with `GRAFANA_PORT`, for example `127.0.0.1:3300` for the isolated L02 stack). Grafana provisions [the JSON](../grafana/dashboards/observability.json) from disk. Changes made in the UI must be exported back to this file. The report-freshness panel addresses the observed reporting incident on 10 December 2026.

The five rows follow the incident investigation order. Queries below use the existing Prometheus datasource. Short windows describe current behaviour; they do not prove attainment over the SLO's 30-day period. An empty result, undefined ratio or unavailable scrape is not a successful outcome.

## 1. Are we meeting our complaint objectives?

These panels put our four headline SLIs first, with the unchanged objectives from `slo/slos.py`. Each opens the existing SLO dashboard for secondary objectives, budgets and burn rates.

| Panel / 30-day objective | Query | Purpose |
|---|---|---|
| Triage within 60 s / 99% | `1 - slo:error_ratio{slo="triaged-in-time",window="1h"}` | Detect complaints not promptly routed. |
| Valid triage attempts / 99% | `1 - slo:error_ratio{slo="valid-triage",window="1h"}` | Detect invalid answers per model attempt. |
| Reached a team / 99.9% | `1 - slo:error_ratio{slo="reached-a-team",window="1h"}` | Detect products that do not map to a team. |
| Answered by deadline / 96% | `1 - slo:error_ratio{slo="answered-in-time",window="1h"}` | Track payment-product deadline outcomes; the objective is not permission to miss legal deadlines. |

## 2. Which service is slow, failing or receiving traffic?

| Panel | Query | Purpose |
|---|---|---|
| HTTP latency, p95 | `histogram_quantile(0.95, sum by (service, le) (rate(http_request_duration_seconds_bucket[1m])))` | Locate a slow instrumented HTTP service. |
| Receipt to routing, p95 | `histogram_quantile(0.95, sum by (le) (rate(complaint_triage_seconds_bucket[1m])))` | Separate routing latency from HTTP response latency; links to Tempo complaints routed after 30 s. |
| HTTP traffic/s | `sum by (service) (rate(http_requests_total{route!="unmatched"}[1m]))` | Compare service workload rates. |
| HTTP 5xx share | `(sum by (service) (rate(http_requests_total{code=~"5..",route!="unmatched"}[1m])) or (0 * sum by (service) (rate(http_requests_total{route!="unmatched"}[1m])))) / sum by (service) (rate(http_requests_total{route!="unmatched"}[1m]))` | Matched routes in both numerator and denominator; zero errors only against an observed denominator, and zero traffic stays undefined. |
| Report freshness: age of last successful output | `(time() - max(batch_last_success_timestamp_seconds{job="workers",instance="report:9100"})) and on() (max(up{job="workers",instance="report:9100"}) == 1) and on() (sum(batch_runs_total{job="workers",instance="report:9100",outcome="success"}) > 0)` | Show stale batch output even when the worker is up; links to report traces and logs. A real success counter is required because the timestamp gauge initializes at startup. |

During the report-fails drill, the scheduled run failed at **20:04:23 CET** while the worker remained up. The last successful output aged past 420 seconds, and the five-minute report ratio was temporarily undefined before showing failures. HTTP service panels could not answer whether a fresh batch output existed. This is the original panel's observed use case; see the [report post-mortem](postmortems/2026-12-10-report-fails.md). Its **420-second guide** combines the verified 300-second schedule and 120-second execution allowance. It is not a new SLO or the execution deadline; update it if those settings change. Missing health or a genuine success gives No data, not zero age.

## 3. Is the LLM causing latency, invalid answers or fallback?

| Panel | Query | Purpose |
|---|---|---|
| Calls by outcome/s | `sum by (service, outcome) (rate(llm_requests_total[1m]))` | Distinguish outcomes; links to triage/drafter logs in Loki. |
| Call duration, p95 | `histogram_quantile(0.95, sum by (service, le) (rate(llm_request_duration_seconds_bucket[1m])))` | See call latency including retries. |
| Stop reasons/s | `sum by (service, reason) (rate(llm_stop_reasons_total[1m]))` | Explain how completed replies ended. |
| Invalid attempts share | `((sum(rate(triage_attempts_total{result="invalid"}[5m])) or (0 * sum(rate(triage_attempts_total[5m])))) / sum(rate(triage_attempts_total[5m]))) and on() (max(up{job="workers",instance="triage:9100"}) == 1)` | Count invalid attempts, including retries; links to semantically invalid triage attempts in Tempo; no data if triage cannot be scraped. |
| Drafts by source/min | `sum by (source) (rate(drafts_total[5m])) * 60` | Reveal template use as well as model drafts. |
| Token-cost estimate, USD/hour | `sum(rate(llm_cost_usd_total[15m])) * 3600` | Project observed token counts at the fixed prices in `lab/llm.py`. Stub tokens/cost are simulated with no provider bill; real-model values still estimate cost, not an invoice. |

## 4. Where is work waiting, returned or newly failing?

| Panel | Query | Purpose |
|---|---|---|
| Triage queue | `max(triage_queue_depth)` | Show work waiting for triage. |
| Dispatch queue | `max(dispatch_queue_depth)` | Show work waiting for manual routing. |
| Team sendbacks/min | `sum(rate(routing_sent_back_total[5m])) * 60` | Expose delayed routing-quality feedback. |
| New failed triages/min | `((sum(rate(triage_outcomes_total{outcome="failed"}[5m])) or (0 * sum(rate(triage_outcomes_total[5m])))) * 60) and on() (max(up{job="workers",instance="triage:9100"}) == 1)` | Show new failures that queue depth can miss; links to failed-triage logs and their trace IDs. |

The failed-triage panel comes from the L01 recovery gap. It counts new failure outcomes, **not outstanding failed complaints**. The report-freshness panel separately supplies the L02 post-mortem finding.

## 5. Is telemetry arriving, and what does it cost?

| Panel | Query | Purpose |
|---|---|---|
| Collector spans/s | `sum(rate(otelcol_receiver_accepted_spans[1m]))`; `sum by (exporter) (rate(otelcol_exporter_sent_spans[1m]))` | Compare receipt and exports separately; Tempo and Phoenix do not receive identical populations. |
| Tempo bytes/day | `sum(rate(tempo_distributor_bytes_received_total[15m])) * 86400` | Project intake at the observed pace, not retained disk size. |
| Prometheus active series | `prometheus_tsdb_head_series` | Track cardinality and its resource cost. |
| Scrape health | `up` | Identify failed scrapes before trusting apparently quiet panels. |

Panel links preserve the selected time range. The invalid-attempt panel uses `{ span.triage.result = "invalid" }`: a successful LLM/HTTP call can yield an invalid answer while the span status is unset, so an error-status search can miss it. An invalid attempt can subsequently be retried and routed successfully; it is not automatically a failed complaint. The routing-latency panel uses `{ span.triage.seconds_since_receipt > 30.0 }`; Loki uses `{service_name=~"triage|drafter"}` for service logs, or `{service_name="triage"} |= "triage failed"` for failures. Loki's provisioned `trace_id` link opens the complaint trace. Empty slow/failure searches can be normal; do not inject faults merely to populate a panel.

This dashboard cannot prove individual complaint recovery, routing/content quality, deadline causality or the fraction of complete traces retained: follow the linked trace/log evidence, original complaint deadlines and the captured-record recovery procedure, and measure trace retention against a defined complaint population.

Queries follow the course demo guide, section 2, with explicit missing-event handling and scrape health added. The original report-freshness query uses existing instrumentation; no new metric was needed.
