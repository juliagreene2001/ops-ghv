# Read-only fallback checks

Use these observations with [the degradation policy](degradation.md). They
do not enable a fault, change a level, replay complaints or enforce the
policy automatically. Record observation times and the selected incident's
affected IDs; aggregate graphs alone do not identify that cohort.

## Before starting and at each review

From the repository root:

```bash
date -u '+%Y-%m-%dT%H:%M:%SZ'
docker compose ps
docker compose exec -T gateway python -m lab.faults list
docker compose exec -T redis redis-cli LLEN desk
```

Compare the queue with its previous observation and with the **strictly
below 50** requirement. At level 4, observe continuously and recheck at
least at the five-second scrape cadence; act sooner if the predicted
growth leaves less time than that plus the time needed to intervene.
Neither the scrape cadence nor manual checks guarantee catching every
brief excursion. Do not start a planned drill without enough headroom.

In Prometheus, run the following separately. Confirm all five expected
targets are present with `up=1`, and that traffic is actually arriving:

```promql
up{instance=~"world:9100|triage:9100|gateway:8000|drafter:8000|report:9100"}
```

```promql
sum(rate(http_requests_total{service="gateway",route="/complaints"}[1m]))
```

`up=1` confirms a metrics endpoint, not worker progress. Level 4 still runs
inside the triage worker: verify that `queue:triage` is being consumed and
`dispatch` outcomes and transfers to the desk progress under active
traffic. A stopped worker needs restoration or a separately reviewed
recovery path; changing the level cannot bypass it.

```bash
docker compose exec -T redis redis-cli LLEN queue:triage
docker compose exec -T redis redis-cli LLEN queue:team:dispatch
```

```promql
sum(triage_outcomes_total{outcome="dispatch"})
```

Compare timestamped readings. Non-growing queues plus an increasing
dispatch counter and desk transfers provide evidence of progress; an
empty queue alone does not. Use logs if counters and queue movement
disagree.

Current queue and actual desk service rate (complaints/second):

```promql
max(dispatch_queue_depth)
```

```promql
sum(rate(dispatch_rerouted_total[1m]))
```

Direct dispatch/unassigned inflow and delayed sendbacks, respectively:

```promql
sum(rate(triage_outcomes_total{outcome=~"dispatch|unassigned"}[1m]))
```

```promql
sum(rate(routing_sent_back_total[1m]))
```

These are inflow estimates with transfer delays; compare successive raw
queue readings too. The nominal desk capacity is 0.2/s, halved by
`dispatch-short`. An idle desk's observed throughput is not a measurement
of its maximum capacity. One-minute averages mix traffic before and after
a switch and are too slow to serve as the only level-4 guard.

For queue length Q and measured service rate mu, Q / mu estimates how long
the currently queued work takes to serve, assuming service continues. With
continuing arrival rate a, Q / (mu - a) estimates time until the queue is
empty **only if mu > a**. Neither estimate includes subsequent team pickup
and answering. With positive queue growth g, (50 - Q) / g estimates time
to the queue guard; intervene before that time, allowing for observation
and control delays. These forecasts need stable rates and are not guarantees.

Current alerts and recent deadline breaches:

```promql
ALERTS{alertstate="firing"}
```

```promql
sum(increase(complaint_deadlines_total{result="breached",psd2="yes"}[5m]))
```

Save baseline alerts and compare their labels. The latter is an
extrapolated count estimate covering a rolling window, not necessarily
new harm caused by this fallback. Investigate new breaches; do not infer
cause or legal scope from every late complaint. Missing series, missing
traffic and undefined ratios do not establish recovery.

For a selected SLO, use its existing `slo:error_ratio` series and objective
in [slos.py](../slo/slos.py) to calculate burn. Compare both windows of the
configured alert; a single five-minute ratio is not that paired alert.
Do not treat the dashboard's observed-history budget percentage as a
projected full-month event allowance. For level 2, inspect representative
template output as well: there is no draft-usefulness SLO.

## Original deadlines and outstanding work

Prometheus currently has no oldest-unanswered-deadline metric. This
read-only snapshot scans retained complaint hashes for operational fields,
including failed work outside queues. It prints counts and up to ten
earliest unanswered records; it never reads narratives or customer names.

```bash
docker compose exec -T gateway python - <<'PY'
import json
import math
import time
from collections import Counter
from datetime import datetime, timezone
from lab.common import REDIS

started = time.time()
keys = sorted(set(REDIS.scan_iter(match="complaint:*", count=500)))
counts = Counter()
unanswered = []
unknown = 0
for start in range(0, len(keys), 500):
    batch = keys[start:start + 500]
    pipe = REDIS.pipeline(transaction=False)
    for key in batch:
        pipe.hmget(key, "status", "received_at", "due_at", "answered_at")
    for key, values in zip(batch, pipe.execute()):
        status, received, due, answered = values
        if status is None:
            unknown += 1
            continue
        counts[status] += 1
        try:
            due_number = float(due)
            if not math.isfinite(due_number) or due_number <= 0:
                raise ValueError("invalid deadline")
            if status == "answered":
                answer_number = float(answered)
                if not math.isfinite(answer_number) or answer_number <= 0:
                    raise ValueError("invalid answer timestamp")
                continue
        except (TypeError, ValueError):
            unknown += 1
            continue
        unanswered.append({"id": key.removeprefix("complaint:"),
                           "status": status, "received_at": received,
                           "due_at": due_number})
finished = time.time()
unanswered.sort(key=lambda row: row["due_at"])
for row in unanswered:
    row["remaining_seconds"] = round(row["due_at"] - finished, 1)
print(json.dumps({
    "started_utc": datetime.fromtimestamp(started, timezone.utc).isoformat(),
    "finished_utc": datetime.fromtimestamp(finished, timezone.utc).isoformat(),
    "scanned_retained_records": len(keys), "status_counts": dict(counts),
    "missing_or_invalid_records": unknown,
    "observed_unanswered": len(unanswered),
    "observed_unanswered_past_due": sum(row["due_at"] <= finished for row in unanswered),
    "earliest_observed_unanswered": unanswered[:10],
    "desk_depth_at_finish": REDIS.llen("desk")
}, indent=2, allow_nan=False))
PY
```

This is an observation over an interval, not an atomic census: arrivals,
answers and expiry can occur during the scan. Stop and investigate a
command error rather than interpreting it as no outstanding work. The
earliest records can belong to other incidents or the baseline; match
their IDs with the affected cohort before attributing the result. The
first FIFO desk entry need not have the earliest deadline because old
complaints can return from wrong teams later.

For a known affected ID, inspect the original record directly:

```bash
complaint_id=PASTE_AN_AFFECTED_ID
docker compose exec -T redis redis-cli HMGET "complaint:$complaint_id" \
  status received_at due_at answered_at within_deadline
```

For a captured provider-failure manifest, the recovery helper's `status`
command in [scripts/README.md](../scripts/README.md) checks **every captured
ID**, including missing/expired records and unchanged timestamps. The
snapshot above does not replace that cohort completion check.

Compare remaining time with estimated queue wait, downstream processing
reserve and intervention time. Record the reserve and its basis before a
planned drill; if it is unknown, record that uncertainty and escalate
instead of claiming the deadline guard is satisfied. In the default lab,
ordinary pickup plus answering alone can take 2.5–12 minutes, with drafting,
sendbacks and scheduling adding time; some dataset cases deliberately
take longer. Twelve minutes is therefore not a guaranteed bound or an
automatically approved reserve. New deadline risk ends planned exposure
even if the error budget still looks healthy.

Keep raw operational IDs in local evidence outside Git. Put only a dated,
reviewed summary in the runbook. Preserve original deadlines and late
outcomes; restoring a level or draining the desk cannot undo a missed
deadline.
