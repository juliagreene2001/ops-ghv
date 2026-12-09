# Degradation hierarchy

*The four levels, from full service to everything at the dispatch desk. Every
loss is measured on our lab, with its date.*

| Level | What runs | What is lost (measured) | Go down to it when | Never use it for | Who decides | How long at most |
|---|---|---|---|---|---|---|
| 1 · Full service | LLM triage, LLM drafts | nothing | — | — | — | — |
| 2 · Template drafts | LLM triage; fixed-template drafts | draft personalisation | [measure on lab] | A drafter-only problem that doesn't touch triage | On-call, alone | [measure on lab] |
| 3 · Keyword rules | Rule-based triage (62.7% right, `lab/rules.py`); drafts unchanged | routing accuracy (~1/3 wrong team vs. LLM) | An LLM-provider failure lasting past a few minutes | A vocabulary/routing-table mismatch (`triage-v2`) — rules don't fix that, they'd hide it | On-call, alone; group review past one shift | [measure on lab] |
| 4 · Everything to the desk | No automated triage | all routing automation | Keyword rules themselves fail | A dispatch-desk capacity problem (`dispatch-short`) — this makes it worse, not better | Whole group | [measure on lab], expected shortest-lived |

*"Go down to it when", "never use it for" and "who decides" are policy,
settled without the lab. "What is lost" and "how long at most" need a dated
run of each level.*

## How we measured

Not yet done — Docker wasn't available this session. Plan: for each level,

```
docker compose exec gateway python -m lab.faults level <n>
```

wait a few minutes, read "Where triage sent complaints" and "Sent back or
unassigned" against the level-1 baseline, then return to level 1 before
testing the next.
