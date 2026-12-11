# 0002: Keep all lab traces and the inputs and outputs of both LLM calls

- **Status:** accepted
- **Date:** 2026-12-10
- **Author:** Ali Vakof
- **Lesson:** L02

## Context

The L02 lab adds traces and logs to the complaint platform. We need to follow a complaint across services and understand the actual request and answer when triage or drafting behaves unexpectedly. Ali selected keeping all traces and full LLM inputs and outputs for this local learning lab.

The model is the local stand-in. OpenInference instruments the shared LLM client used by **both triage and the drafter**. “Full content” means the request actually sent to that client and the response received; it does not reverse any application truncation of the original complaint. The collector sends all collected spans to Tempo, the LLM spans to Phoenix, and logs to Loki. LLM content can therefore be present in **both Tempo and Phoenix**, not only the LLM viewer. The lab letters are public and pseudonymised, but their contents should not be copied into our repository or published evidence.

This record states the chosen policy and the limits visible in the checked-in configuration. Two fifteen-minute intake measurements and a repeated check of slow-trace coverage are recorded below. Loki/Phoenix store policies were activated on 10 December; completed expiry, residual-copy controls and peer review remain incomplete.

## Options considered

| Decision / option | For | Against |
|---|---|---|
| Keep LLM inputs and outputs for both services | Lets us inspect the exact prompt, complaint text sent to the model, and answer during diagnosis. | More stored content, larger records and greater consequences if someone gains access. |
| Mask inputs and outputs for both services | Keeps model, tokens, latency and outcome while reducing content exposure. | Cannot establish from the trace what the model actually read or produced. |
| Retain selected content only | Could preserve a narrow diagnostic need with less content. | Requires an explicit field selection and verified filtering; the current lab does not implement that policy. |
| Keep all traces | Preserves the intended population without deliberately dropping rare failures; simple to explain. | Highest telemetry volume; exporter loss and incomplete traces can still occur. |
| Head sampling | Reduces volume at the source. | Chooses before the outcome; rare failed or slow complaints can be dropped. |
| Tail sampling | Can prefer slow, failed or fallback complaints. | More collector state and policy complexity; late spans and wrong selection conditions can lose the evidence we intended to retain. The supplied tail pipeline applies to Tempo; Phoenix and logs need separate consideration. |

## Criteria

For this attended lab we prioritise explaining an individual complaint, preserving uncommon failures, and a policy we can check ourselves. Keeping all traces with content best supports those aims at the lab's intended traffic. Actual intake and slow-trace coverage are measured below; comparative storage advantages and terminal-failure trace coverage remain unmeasured.

Access and storage duration are separate criteria. Loopback access limits network exposure but does not provide named-user authorisation, and keeping all traces does not mean keeping them forever.

## Decision

Keep all locally generated complaint traces, with the full LLM inputs and outputs for **both triage and drafting**, using the default collector pipeline rather than the tail-sampling configuration. Ali approved 24-hour local raw trace/log retention, seven days for raw diagnostic exports, and keeping reviewed hand-in evidence. Keep the LLM stand-in and attended interfaces local; verify expiry and record independent review of any deployment.

### Configuration and access boundary

- The selected sampler is `parentbased_always_on` with no deliberate ratio-based sampling. A parent-based sampler follows an inherited parent decision; it is not a guarantee that every externally supplied unsampled trace becomes sampled.
- Content masking is disabled for both LLM call sites. Before a future run, verify the effective sampler, collector configuration and content settings inside both services, and inspect a representative trace; a value written in a host `.env` file alone does not establish that it reached a container.
- The attended L02 launch uses loopback host bindings: Grafana `127.0.0.1:3300`, Prometheus `127.0.0.1:9091`, gateway `127.0.0.1:8401`, and Phoenix `127.0.0.1:6007`. Base Compose now also defaults to loopback on its standard ports. Overrides can broaden access, so preserve the address on restart. The collector and stores communicate on the local Docker network.
- Intended readers are the lab operator and group members participating in the exercise or review. Actual controls are weaker than individual accounts: Grafana permits anonymous Admin access, Phoenix authentication is disabled, and local processes or people with access to the machine can reach the interfaces. Do not describe this as role-based access control or production-ready access management.
- Phoenix usage telemetry is disabled in Compose. No hosted model is selected. If the deployment or model changes, review the data destinations and access boundary again.

### Approved storage duration and enforcement status

| Store | Policy and enforcement | Limit of that statement |
|---|---|---|
| Tempo | `block_retention: 24h`; named `tempo-data` volume | A configured trace retention period, not proof of exact deletion timing or of deletion from exports/backups. |
| Prometheus | `--storage.tsdb.retention.time=7d`; named `prometheus-data` volume | Applies to metrics, not logs or LLM content in other stores. |
| Loki | 24h retention with Compactor, filesystem storage and a named volume; activated 2026-12-10 | Chunk removal follows retention scans and a configured 2h delay after marking; lookback limits are not physical erasure. A completed expiry sweep has not been verified. |
| Phoenix | One-day Default policy with hourly UTC sweeps, applied and read back 2026-12-10 | In pinned 21.1.0, the environment variable alone does not update an existing policy or change its weekly schedule. Hourly sweep delay, SQL storage remnants and backups remain limitations; completed expiry is not verified. |
| Raw diagnostic exports | Seven-day cleanup of a marked, dedicated lab `raw/` directory; preview first, explicit apply | Existing mixed-directory exports are excluded until inventoried. File mtime determines eligibility; no scheduler or secure erasure is claimed. |
| Reviewed hand-in evidence | Retained outside the raw-export cleanup root | Review/minimise content before retaining it. |
| Container stdout/stderr logs | Keep logging enabled for diagnosis and the planned measurement | Docker's standard drivers have size/count rotation, not an age TTL. The 24h policy is not yet enforced for these copies. |

The [retention procedure](../retention.md) records exact-version sources, cold-copy checks, the successful activation and the Docker-log limitation. The active storage layout is now in the base Compose file. Existing ephemeral installations still need a separately verified migration; volume declarations alone do not copy their data. Container shutdown is not evidence that every copy was deleted. Scheduled expiry and remaining copies require separate verification.

### Cost of collecting complaint text

A prompt or reply can identify a customer through the account details or events it describes. Before using real complaints, the controller must document the purpose and lawful basis, justify which fields it needs, and set a retention period for each copy. Our 24-hour local and seven-day export settings are lab choices. A production starting point is to retain timing, errors and model versions and redact complaint text before export. On-call could still locate a slow call but would lose the exact wording needed to reproduce a bad classification. [GDPR Articles 5, 6 and 25](https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng/)

An applicable erasure request can span traces in Tempo and Phoenix, logs in Loki or Docker, and exported files. These stores have different deletion mechanisms. The lab has no verified procedure for locating and selectively erasing every copy, including restored backups. Before production, map the copies, test erasure and expiry, document any applicable exception, replace anonymous access with authenticated roles, and audit who reads or exports full text. Bring those results and the access policy to the privacy and risk review. [GDPR Articles 17 and 32](https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng/)

## Consequences

We can investigate actual prompts and answers and connect metrics, logs and traces without deliberate trace sampling. We also retain more data. Collection queues, memory limits, exporter failures, process exit and broken trace propagation can still leave missing or incomplete traces; “keep all” is an intended collection policy, not a measured 100% success claim.

Evidence for the policy and outstanding operational checks:

| Required measurement | Evidence to record | Current result |
|---|---|---|
| Fifteen minutes with the selected policy | Start/end timestamps, active settings, traffic and workload conditions; `increase(tempo_distributor_bytes_received_total[15m])` at the recorded end time | Reference: 18:30–18:45 CET on 2026-12-10, includes the dispatch-short rehearsal; 24,479,826 estimated incoming bytes |
| Tempo intake per day at that pace | Measured fifteen-minute intake multiplied by `86400 / 900`; label it a projection, not a day-long observation or retained disk size | Reference projection: 2.350 GB/day (2.189 GiB/day); not measured disk use |
| Share of slow complaints retaining a trace | Define “slow” before measurement; identify the complaint population independently in logs/metrics, then report matching retained traces as numerator/denominator and check path completeness | Repeat window: 1,020/1,020 slow-routing event traces and latency spans present; all 1,020 split from receipt context |
| Share of failed complaints retaining a trace | Define failure and its independent complaint population; report matching retained traces as numerator/denominator, with the observation/query time | No terminal triage failures in the fixed window: N/A. Separately, 78/78 template-draft traces and relevant spans present |

A population with no slow or failed complaints is **not measured**, not 100%. Collector span totals are not complaint-trace counts, and adding Tempo and Phoenix exports is not a retention calculation. Preserve query times and trace IDs rather than copying the letters or full model messages into the final documents.

The course asks for the share of **slow or failed** complaints retaining a
trace. The nonzero slow population below supplies that measurement; the
zero terminal-failure population does not justify inventing a percentage
or extending a fault to generate one.

### Reference measurement, 2026-12-10

The [reviewed measurement receipt](../exercises/evidence/2026-12-10-telemetry-reference.json)
covers exactly 17:30:00–17:45:00 UTC (18:30–18:45 CET), collected
retrospectively at 19:10:53 CET. It includes the Part 1 dispatch-short
rehearsal at level 1; it is not an all-faults-off baseline. Tempo had 180
five-second health observations, all up, with no intake-counter reset;
the collector's minimum recorded health was also up. The intake estimate
uses Prometheus `increase`, so scrape-edge extrapolation applies.

Independent container stdout contained 1,841 routed triage events and
1,862 draft-written events in that interval. None qualified as routing
slower than 30 seconds, terminal triage failure, or template drafting.
The slow/failed retention denominators are therefore zero and their
fractions are N/A. This does not demonstrate retention of rare failures.
Non-JSON access-log lines were excluded; no malformed selected JSON was
reported. Logs surviving rotation/recreation are still a limitation.

At 19:11:48 CET, inspection of both unchanged containers confirmed the
stub, `parentbased_always_on`, and both content-masking flags false;
their recorded starts precede the measurement. Representative Tempo
traces were also inspected with LLM content. These are configuration and
sample checks, not proof that every full trace arrived.

### Slow-routing measurement during the mystery repeat, 2026-12-10

The fixed window was **19:14:52.916–19:29:52.916 CET**, exactly 900
seconds. Its definitions were saved at 19:17:07 CET, before the window
ended. This is a measurement during the mystery exercise, not a healthy
baseline or the complete thirty-minute incident population. No sampler,
collector, retention or service restart changed the window.

“Slow” here means a completed routing event taking **more than 30
seconds** from receipt, as selected for the tracing comparison; the
routing SLO separately uses 60 seconds. Container stdout supplied the
independent denominator: unique complaint IDs with a qualifying outcome
inside the fixed window, including complaints received earlier and
excluding outcomes that had not happened yet. Template drafts and
terminal triage failures were counted separately.

| Category | Independent complaints | Event trace present | Relevant category span present | Receipt context |
|---|---:|---:|---:|---|
| Routing >30s | 1,020 | 1,020/1,020 (100%) | 1,020/1,020 (100%) | All 1,020 had a different event trace ID from receipt |
| Terminal triage failure | 0 | N/A | N/A | N/A |
| Template draft | 78 | 78/78 (100%) | 78/78 (100%) | 67 split, 11 shared the receipt trace ID |

The first lookup ran at 19:33:19–19:33:41 CET, after 206.763 seconds of
ingestion grace; the second ran at 19:35:26–19:35:47, after 333.274
seconds. Selected stdout events, category counts and fixed-time metric
results were identical. There were no 404 or unresolved trace queries.
This is observed coverage at those times, **not proof of a complete
end-to-end trace or future retention**. The split IDs demonstrate why
keeping every fragment does not by itself preserve the complaint's path.

Tempo received an estimated **20,700,140 bytes** in the window, projecting
to **1.987 GB/day (1.851 GiB/day)** at that pace. This measures distributor
intake, not retained disk space. Prometheus recorded 180 five-second
Tempo health samples, all up, no intake-counter reset, and collector
minimum health up. Its interpolated slow-event estimate was 1,018.651;
the log-based denominator was 1,020. Scrape-edge extrapolation and
millisecond rounding mean these should not be forced to match.

Read-only inspection confirmed `parentbased_always_on` for world,
gateway, triage and drafter, full-content flags for both LLM services,
and the collector's actual `--config=/etc/otelcol/config.yaml` command
with the matching mounted directory. Container starts predated the
window. Among the retrieved traces, 1,109 LLM spans had input attributes
and 1,031 had output attributes; failed calls need not have a model
response, so an absent output is not evidence that it was masked.

The [reviewed receipt](../exercises/evidence/2026-12-10-telemetry-mystery-repeat.json)
contains the definitions, collection times, aggregate counts, selected
runtime settings, reproducible queries and source/evidence hashes.
Full local lookup records stay outside the repository. This check
supports the chosen collection policy for the observed slow population;
it also exposes a separate propagation problem that sampling cannot fix.

Source configuration: [Compose](../../compose.yaml), [collector](../../collector/config.yaml), [Tempo](../../tempo/tempo.yaml), [telemetry setup](../../lab/telemetry.py), and [lab settings](../../LAB.md). Course basis: L02 project section 5 (telemetry ADR) and lecture sections 6–7 (sampling and LLM content).
