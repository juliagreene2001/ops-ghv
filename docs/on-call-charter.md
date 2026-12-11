# On-call charter

## Scope and hours

The rota covers the platform's nine containers (`compose.yaml`): `gateway`,
`triage`, `drafter`, `report`, `world`, `llm`, `redis`, `prometheus`,
`grafana`. On-call also diagnoses dispatch backlog and coordinates the
response to a staffing shortfall (`docs/runbooks/dispatch-short.md`). The
scenario's operations lead, represented by the group in the lab, owns
staffing and capacity decisions; the response cannot assume extra people
are available just because the queue is growing.

For the L02 lab, the same scope also covers `collector`, `tempo`, `loki`
and `phoenix`, bringing the isolated stack to thirteen services. A healthy
application with missing traces or logs still needs observability diagnosis;
check collection and storage before interpreting absent telemetry as no
incident. The original L01 stack remains separate.

The company scenario proposes 24/7 operational coverage. Its complaint
deadlines are counted in business days; this coverage choice does not make
the legal clock a continuous wall-clock timer.

The compressed lab is different: one simulated business day is one real
minute, so the default deadline is 15 real minutes. Rehearsals are attended.
The named primary watches the running lab continuously, including backlog
and deadline outcomes after a fault is switched off. Hand over explicitly
to the secondary if the primary cannot continue watching. Company response
times and next-business-day ticket handling are not permission to leave a
lab incident unattended or wait while its deadline approaches.

## The rota

For the company scenario, primary and secondary rotate weekly among the
active on-call members. In this two-person project team (following
notification to the professor on 11 December 2026 that the third registered
member is not participating), Ali Vakof holds primary on-call and Julia
Greene holds accepted secondary on-call.
Handover: a short written note at a fixed weekly time — open incidents,
anything degraded and why, any switch left on from testing. Secondary
takes over if primary doesn't respond to a page within 15 minutes.

Name the primary and secondary before each attended lab rehearsal; its
immediate escalation rules below take precedence over that company timing.

No tertiary: if one member is out for a full week, the other two split
primary rather than leave a single point of failure.

## What pages whom, and what opens a ticket

| SLO | Severity | Burn-rate rules & paired windows | Who | First action |
|---|---|---|---|---|
| `triaged-in-time` (obj. 0.99) | Page + Ticket | Page: `>14.4x` (`1h` & `5m`), `>6x` (`6h` & `30m`); Ticket: `>1x` (`3d` & `6h`) | Primary (page now; ticket next business day) | `lab.faults list`; `llm-overloaded.md` if the LLM is unreachable — rehearsal (2026-12-09) showed this is the SLI that actually catches that failure, not `valid-triage`/`reached-a-team` |
| `valid-triage` (obj. 0.99) | Page + Ticket | Page: `>14.4x` (`1h` & `5m`), `>6x` (`6h` & `30m`); Ticket: `>1x` (`3d` & `6h`) | Primary (page now; ticket next business day) | Check `triage`/`llm` logs for malformed or truncated (not unreachable) responses |
| `reached-a-team` (obj. 0.999) | Page + Ticket | Page: `>14.4x` (`1h` & `5m`), `>6x` (`6h` & `30m`); Ticket: `>1x` (`3d` & `6h`) | Primary (page now; ticket next business day) | `triage-v2.md` if routing/vocabulary-caused |
| `answered-in-time` (obj. 0.96) | Ticket only | Ticket: `>1x` (`3d` & `6h`); no page rules (`pages: False`) | Primary, next business day | Audit breached complaints; usually tail of an already-paged incident |
| `routed-right` (obj. 0.98) | Page + Ticket | Page: `>14.4x` (`1h` & `5m`), `>6x` (`6h` & `30m`); Ticket: `>1x` (`3d` & `6h`) | Primary (page now; ticket next business day) | Check for routing-table/prompt mismatch or degraded level-3 rules |
| `gateway-available` (obj. 0.999) | Page + Ticket | Page: `>14.4x` (`1h` & `5m`), `>6x` (`6h` & `30m`); Ticket: `>1x` (`3d` & `6h`) | Primary (page now; ticket next business day) | Check 5xx rate and `gateway` logs |
| `drafts-fast` (obj. 0.99) | Page + Ticket | Page: `>14.4x` (`1h` & `5m`), `>6x` (`6h` & `30m`); Ticket: `>1x` (`3d` & `6h`) | Primary (page now; ticket next business day) | Check `drafter`/LLM latency; consider level 2 template drafts |
| `report-on-time` (obj. 0.95) | Page + Ticket | Page: `>14.4x` (`1h` & `5m`, >0.72), `>6x` (`6h` & `30m`, >0.30); Ticket: `>1x` (`3d` & `6h`, >0.05) | Primary (page now; ticket next business day) | Check `report` logs. Matches current `slo/slos.py` (no `pages: False` override); making it ticket-only is a follow-up config change + `slo/build.py` rebuild |
| `desk-queue-short` (obj. 0.99) | Page + Ticket | Page: `>14.4x` (`1h` & `5m`), `>6x` (`6h` & `30m`); Ticket: `>1x` (`3d` & `6h`) | Primary (page now; ticket next business day) | `dispatch-short.md` |

All alert rules and paired windows above match what `slo/build.py` currently
emits into `prometheus/rules.yml` from `slo/slos.py` (each threshold is
`burn_rate × (1 − objective)`). `answered-in-time` is currently the only SLO
with `pages: False`; burn-rate windows have not yet been re-derived from our
own traffic (`docs/slos.md`).

## Escalation

In the company scenario, no ack within 15 minutes, or no resolution within
30, escalates to secondary. These are company response limits, not waiting
periods for the compressed lab.

During an attended lab, involve the secondary immediately when a fallback
review is due or a deadline, queue or error-budget guard is reached, as
defined in [the degradation hierarchy](degradation.md). Follow its review
and exit conditions; do not wait for the company acknowledgement timer or
an additional alert before responding to an observed guard.

The primary may authorize levels 2 and 3 when their documented conditions
apply. Level 4 requires the whole group. If both on-call members are
unreachable, or the decision exceeds their authority (including level 4 or
a leaked key), escalate to the whole group. Escalation does not itself
authorize a more degraded level or an extension beyond an agreed limit.

## One cause, several pages

Group pages into one incident when their timing and the diagnosis support
a shared cause. For example, a vocabulary mismatch can cause unassigned
complaints and then a dispatch backlog; confirm the release and routing
outcomes before grouping the routing and queue alerts. Invalid model
responses do not automatically imply unassigned complaints, and two alerts
firing together do not by themselves establish a common cause.

Whoever acknowledges the first page owns the incident and later alerts
linked to it, including delayed deadline effects after routing recovers.
Open a separate incident when the diagnosis identifies a different cause;
do not split a known delayed consequence solely because its alert arrives
later.

## When a post-mortem is due

One incident spending >20% of any SLO's 30-day error budget, or a
platform-caused missed legal deadline for a payment-service complaint,
regardless of budget share. A late complaint in another category, or a
dataset-driven late answer without established platform causation, is not
automatically that legal-deadline trigger; investigate and record the
cause and customer impact.

The 20% threshold triggers a post-mortem. It is not permission to keep
causing harm until that much budget is spent, and it does not override the
earlier review and exit guards in [the degradation hierarchy](degradation.md).
