# Chaos experiment 001: reduced dispatch capacity

This is the project record of the **already completed L02 Exercise 1
Part 1**, not a new run. Its six-field card was committed before injection
in `ad62c3a`, in `docs/exercises/2026-12-10-l02-ex1.md`. This later index
preserves that provenance and the actual measured duration. The course
asks for a prewritten L01-runbook test and a dated runbook update; it does
not set a minimum duration for this separate chaos deliverable.

| Field | Decision / observed result |
|---|---|
| Steady state | Level 1, all faults OFF, normal routing, desk queue 0; preliminary arrival rate 2.16949/s and desk throughput 0.02687/s. Business deadline SLI was not yet present, so no healthy business baseline is claimed. |
| Hypothesis | With only `dispatch-short` active for at most five minutes, every recorded five-minute `desk-queue-short` success remains >=99%. |
| Injection | Halve dispatch capacity at level 1 in the isolated stub lab; maximum planned exposure 300 seconds. |
| Blast radius | Work needing manual dispatch, only in `ops-ghv-l02-upgrade`. Original L01 runtime unchanged. |
| Abort condition | Original pre-run guards: desk >=50; desk complaint with <=735 seconds remaining, or unreadable deadline; essential telemetry failure or loss of observation. The deadline reserve was a stated assumption, not a proven processing bound. |
| Result | Supported over **285.291 seconds**, 18:39:59.655–18:44:44.946 CET on 2026-12-10: 57 samples, minimum desk SLI 100%, queue peak 0, no firing alert or guard-triggered stop. Cleanup began early to stay within the 300-second maximum. Do not describe this as an observed full five minutes. |

Desk reroute and team-sendback counters each rose 32→39 (+7); accepted
gateway requests rose 1942→2527 (+585). Selected scrape timestamps were
slightly before the control boundaries, so counter differences have
boundary uncertainty. No desk IDs were caught in samples; neither their
minimum deadline headroom nor their eventual answer outcomes was verified
by this experiment.

The result shows spare capacity under this traffic mix. It does not show
capacity during large triage spillover or measure cold-start alert latency.
The [dispatch runbook](../runbooks/dispatch-short.md) has the dated
2026-12-10 update: use queue trend, incoming desk work and deadline headroom;
do not infer staffing needs from the switch alone.

See the [full experiment card and result](../exercises/2026-12-10-l02-ex1.md)
and [reviewed evidence](../exercises/evidence/2026-12-10-dispatch-short.json).
The distinct ten-minute project incident is documented separately; this
short capacity test is not relabelled as that post-mortem.
