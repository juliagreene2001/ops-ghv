# Degradation hierarchy

*The four levels, from full service to everything at the dispatch desk. Every
loss is measured on our lab, with its date.*

| Level | What runs | What is lost (measured) | Go down to it when | Never use it for | Who decides | How long at most |
|---|---|---|---|---|---|---|
| 1 · Full service | LLM triage, LLM drafts | nothing | — | — | — | — |
| 2 · Template drafts | LLM triage; fixed-template drafts | draft personalisation; `drafts-fast` reads 100% (up from measuring latency, since templates are instant — the SLI itself stops being meaningful at this level) | A drafter-only problem that doesn't touch triage | On-call, alone | 2 min measured, no ceiling found — templates never fail or queue |
| 3 · Keyword rules | Rule-based triage (62.7% right against the dataset's true label, `lab/rules.py`); drafts unchanged | routing accuracy: 92.9% `routed-right` measured (vs. 100% at level 1, this run), i.e. ~7% sent back — a laxer measure than the 62.7% figure, since it only catches a team *noticing*, not every mismatch against ground truth | An LLM-provider failure lasting past a few minutes | A vocabulary/routing-table mismatch (`triage-v2`) — rules don't fix that, they'd hide it | On-call, alone; group review past one shift | 3 min measured, no ceiling found yet — rules never block or queue |
| 4 · Everything to the desk | No automated triage | all routing automation; desk queue jumped from 43 (baseline) to 368 in under 3 minutes (`dispatch` outcome rate ~1.0/s, close to the full complaint arrival rate), `desk-queue-short` failing the whole window | Keyword rules themselves fail | A dispatch-desk capacity problem (`dispatch-short`) — this makes it worse, not better | Whole group | 3 min measured; queue was still climbing when we reverted — expected shortest-lived of the four given how fast it saturates |

*"Go down to it when", "never use it for" and "who decides" are policy,
settled without the lab. "What is lost" and "how long at most" for levels 2
and 4 still need a dated run — level 3 is measured below.*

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
