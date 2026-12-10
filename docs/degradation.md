# Degradation hierarchy

*The four levels, from full service to everything at the dispatch desk. Every
loss is measured on our lab, with its date.*

| Level | What runs | What is lost (measured) | Go down to it when | Never use it for | Who decides | How long at most |
|---|---|---|---|---|---|---|
| 1 · Full service | LLM triage, LLM drafts | nothing | — | — | — | — |
| 2 · Template drafts | LLM triage; fixed-template drafts | draft personalisation; measured 2026-12-09 (2 min, level 2, normal traffic): `drafts-fast` read 100% because templates are instant, so the latency SLI stops distinguishing draft quality at this level | A drafter-only latency or failure problem (`drafts-fast` burning) that does not touch triage | An LLM-provider outage affecting triage (`llm-overloaded`) or a triage vocabulary mismatch (`triage-v2`) — level 2 still calls the LLM for triage | Primary on-call, alone | Up to 24 hours without group sign-off. Escalate to the full group past 24 hours; exit once drafter LLM latency returns within objective under a canary check (lab run was 2 min on 2026-12-09; not a ceiling) |
| 3 · Keyword rules | Rule-based triage (62.7% right against the dataset's true label, `lab/rules.py`); fixed-template drafts (`lab/drafter.py` uses templates at every level ≥ 2) | draft personalisation plus routing accuracy — measured 2026-12-09 (3 min, level 3, normal traffic): `routed-right` dropped from 100% to 92.9% (~7% sent back — laxer than the 62.7% ground-truth figure because it only catches a team *noticing*); `reached-a-team` stayed 100% | An LLM-provider failure (`llm-overloaded`) lasting past a few minutes | A vocabulary/routing-table mismatch (`triage-v2`) — rules don't fix that, they hide it | Primary on-call, alone; group review required past 4 hours | Up to 4 hours without group review; 12 hours hard cap before formal incident review or provider failover. Escalate sooner if sendbacks push dispatch queue > 50 (`desk-queue-short` burning). Exit once LLM provider health is confirmed and test triage calls succeed (lab run was 3 min on 2026-12-09; not a ceiling) |
| 4 · Everything to the desk | No automated triage (every complaint sent to the dispatch desk); fixed-template drafts (`lab/drafter.py` at level ≥ 2) | all routing automation and draft personalisation — measured 2026-12-09 (2.5 min, level 4, normal traffic): desk queue jumped from 43 (baseline) to 368 (`dispatch` outcome rate ~1.0/s, `desk-queue-short` failing throughout) | Both LLM triage and keyword rules (level 3) are failing or actively misrouting complaints | A dispatch-desk capacity problem (`dispatch-short`) — this sends more volume to a short-staffed desk and makes it worse | Whole group | 30 minutes maximum before mandatory group checkpoint (at the ~1.0/s dispatch inflow observed on 2026-12-09, 30 min adds ~1,800 complaints to a 0.2/s desk — ~2.5 hours of recovery backlog). Exit to level 3 or level 1 as soon as automated triage is safe to re-enable |

*"Go down to it when", "Never use it for", "Who decides", and "How long at
most" are operational policy limits (not rehearsal durations). "What is lost"
for levels 2, 3 and 4 was measured on the lab on 2026-12-09 (details below);
the duration caps are policy ceilings rather than long-run lab measurements.*

Worth noting from the level-3 run: `lab/rules.py`'s `classify()` always
returns a mapped team (falls back to "Checking or savings account" if no
keyword matches), so it never produces an `unassigned` outcome —
`reached-a-team` stayed at 100% the whole time. Level 3 trades "some
complaints silently go to the wrong team" (caught later by `routed-right`)
for "nothing is ever left unrouted" — the opposite failure mode from level 4.

## How we measured

**Level 3, measured 2026-12-09:** `docker compose exec gateway python -m
lab.faults level 3`, 3 minutes of normal traffic, read on Prometheus:
`sum by (outcome) (rate(triage_outcomes_total[5m]))` showed `rules` outcomes
replacing `routed` ones (the window still blended some pre-switch traffic);
`routed-right` (`1 - rate(routing_sent_back_total) / rate(triage_outcomes_total{outcome=~"routed|rules"})`)
read 92.9%, down from 100% at level 1 baseline; dispatch queue depth stayed
at 43, under the 50 threshold (`desk-queue-short` did not fire — this
switch doesn't touch the desk's own capacity). Returned to level 1
afterward.

**Level 2, measured 2026-12-09:** 2 minutes, `drafts-fast` read 100% — templates
are instant, so the SLI stops distinguishing anything at this level; the
real loss (personalisation) isn't something Prometheus measures.

**Level 4, measured 2026-12-09:** 2.5 minutes, dispatch queue depth went
from 43 to 368, `dispatch` outcome rate ~1.0/s (almost the full arrival
rate), `desk-queue-short` failing throughout. Reverted to level 1 before the
queue could grow further.
