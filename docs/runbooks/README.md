# Runbooks

## Why these three failures

*The three failures most likely to hurt Norvane Finance, chosen from the lab's
switches: how likely each is, and what it costs when it happens, measured on
our lab with its date. One of the three covers the LLM provider refusing
calls or unreachable.*

| Failure | Runbook | How likely | What it costs (measured) |
|---|---|---|---|
| LLM provider overloaded/unreachable (`llm-overloaded`) | [llm-overloaded.md](llm-overloaded.md) | Highest: a third-party dependency we don't control; the required gap | Measured 2026-12-09 (`lab.faults on llm-overloaded`, 2.5 min, level 1, normal traffic): `triaged-in-time` drifted 99.89% → 98.9%; 8 of ~4,046 complaints stuck at `status=triage_failed` outside all queues; `valid-triage`/`reached-a-team` stayed at 100%. Explicitly unmeasured: oldest stuck complaint's distance to deadline, time to 20% budget burn, and live execution of the requeue sweep |
| New triage prompt breaks category names (`triage-v2`) | [triage-v2.md](triage-v2.md) | Self-inflicted, on our own deploys; silent (no error, just wrong routing) | Measured 2026-12-09 (`lab.faults on triage-v2`, 2.5 min, level 1, normal traffic): `reached-a-team` fast-burned 100% → 85.9% (`unassigned` rate 0 → ~0.27/s); `routed-right` stayed 98.3%. Explicitly unmeasured: exact `unassigned` complaint count in Redis and post-rollback `routing_sent_back_total` delta |
| Dispatch desk loses half its staff (`dispatch-short`) | [dispatch-short.md](dispatch-short.md) | A people failure; the desk is the catch-all for everything else going wrong, so it compounds | Measured 2026-12-09 (`lab.faults on dispatch-short`, 3 min, level 1, normal traffic, starting from an already-elevated queue draining after a level-4 test): queue reversed from draining (381 → 338) to growing (338 → 390, +52 complaints in 3 min). Explicitly unmeasured: cold-start alert latency for `desk-queue-short` from a drained queue (<50) and count of queued complaints near deadline |

Chosen over the remaining switches (`llm-malformed`, `llm-slow`,
`report-fails`) because: `llm-overloaded` is the required case; `triage-v2`
is the likeliest self-inflicted failure and the hardest to notice (no infra
alert, only output-quality); `dispatch-short` makes every other failure
worse, since `llm-overloaded`, `triage-v2` and ordinary unassigned
complaints all end up at the desk. `llm-malformed`/`llm-slow` are variants
of the same provider-risk family as `llm-overloaded`; `report-fails` only
affects the nightly batch report, lower stakes than a live complaint.

Copy `_template.md` for each runbook, named after the failure.
