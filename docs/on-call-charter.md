# On-call charter

## Scope and hours

The rota covers the platform's nine containers (`compose.yaml`): `gateway`,
`triage`, `drafter`, `report`, `world`, `llm`, `redis`, `prometheus`,
`grafana`. It does not cover the dispatch desk's own staffing
(`docs/runbooks/dispatch-short.md`'s territory) — on-call responds to the
*system* degrading, not a staffing shortfall, though the two often coincide.
24/7: the PSD2 clock doesn't stop outside office hours.

## The rota

Primary and secondary rotate weekly among the group's three members.
Handover: a short written note at a fixed weekly time — open incidents,
anything degraded and why, any switch left on from testing. Secondary
takes over if primary doesn't respond to a page within 15 minutes.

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

No ack within 15 minutes, or no resolution within 30: escalates to
secondary. Both unreachable, or a decision neither can make alone
(degrading below level 3, a leaked key): escalates to the whole group.

## One cause, several pages

Pages sharing a time window and a plausible cause are one incident (e.g.
`valid-triage` + `reached-a-team` firing together — triage can't answer, so
nothing reaches a team either). Whoever acknowledges the first page owns
it and any later page sharing its cause. A page starting after resolution,
or on an unrelated SLO, is a new incident.

## When a post-mortem is due

One incident spending >20% of a 30-day error budget, or any missed PSD2
deadline — regardless of budget share.
