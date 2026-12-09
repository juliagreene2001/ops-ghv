# Degradation hierarchy

*The four levels, from full service to everything at the dispatch desk. Every
loss is measured on our lab, with its date.*

| Level | What runs | What is lost (measured) | Go down to it when | Never use it for | Who decides | How long at most |
|---|---|---|---|---|---|---|
| 1 · Full service | LLM triage and LLM drafts | nothing | — | — | — | — |
| 2 · Template drafts | LLM triage; drafts come from a fixed template, not the LLM | personalisation in the agent's first draft (`drafts-fast` no longer applies, since there's no LLM call to be slow) | [measure on lab] | A drafter-only problem (`llm-slow`, `llm-malformed` on drafts) that doesn't affect triage — don't drop triage quality to fix a drafting problem | On-call engineer, alone | [measure on lab] |
| 3 · Keyword rules | Rule-based triage (`lab/rules.py`, right 62.7% of the time on the 8,000-complaint dataset); drafts still from the LLM unless also at level 2 | routing accuracy: roughly a third of complaints route to the wrong team compared with the LLM | Any LLM-provider failure expected to last more than a few minutes (`llm-overloaded`, `llm-slow`), or a `valid-triage`/`reached-a-team` page whose first check doesn't clear quickly | A routing-table/prompt mismatch (`triage-v2`) — keyword rules don't fix a vocabulary problem, since they have their own separate, unaffected classification logic, so this would hide the real issue rather than route correctly | On-call engineer, alone; group review if it lasts beyond one shift | [measure on lab] |
| 4 · Everything to the desk | No automated triage at all; every complaint goes straight to the dispatch desk | all routing automation; the desk must read and route 100% of volume by hand | Keyword rules themselves are failing or unavailable (not just the LLM) — i.e. triage can't run at all | Any failure that is itself about the dispatch desk's own capacity (`dispatch-short`) — see `docs/runbooks/dispatch-short.md`: this level makes that failure worse, not better | Whole group, not on-call alone, given how much capacity it costs | [measure on lab] — expected to be the shortest-lived level |

*"Go down to it when", "never use it for" and "who decides" are policy
decisions, settled without needing the lab up. The "what is lost (measured)"
and "how long at most" columns, and the table above's blanks, need a dated
run of each level on our lab — see below.*

## How we measured

*The commands, the date, how long each level ran, and what we read on the
dashboard. Not yet done: Docker wasn't available for this session. For each
level, the plan is:*

```
docker compose exec gateway python -m lab.faults level <n>
```

*wait a few minutes, read the "Where triage sent complaints" and "Sent back
or unassigned" dashboard panels against the level-1 baseline, then
`docker compose exec gateway python -m lab.faults level 1` to return to full
service before testing the next level.*
