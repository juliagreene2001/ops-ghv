# Runbooks

## Why these three failures

*The three failures most likely to hurt Norvane Finance, chosen from the lab's
switches: how likely each is, and what it costs when it happens, measured on
our lab with its date. One of the three covers the LLM provider refusing
calls or unreachable.*

| Failure | Runbook | How likely | What it costs (measured) |
|---|---|---|---|
| LLM provider overloaded/unreachable (`llm-overloaded`) | [llm-overloaded.md](llm-overloaded.md) | Highest of the six: a third-party dependency we don't control, and the one gap the lecture left open | [measure on lab: run `llm-overloaded`, read `valid-triage` and `reached-a-team` on the dashboard, date it] |
| New triage prompt breaks category names (`triage-v2`) | [triage-v2.md](triage-v2.md) | Happens on our own deploys, not a third party — every prompt change risks it, and it's silent (no error, just wrong routing) | [measure on lab: run `triage-v2`, read `reached-a-team`/`routed-right` on the dashboard, date it] |
| Dispatch desk loses half its staff (`dispatch-short`) | [dispatch-short.md](dispatch-short.md) | A people failure, not a code one, so harder to roll back; the desk is the catch-all for every unassigned or sent-back complaint, so it compounds whatever else is going wrong | [measure on lab: run `dispatch-short`, read `desk-queue-short` and `complaint_deadlines_total`, date it] |

We chose these three over the other switches in `lab.faults list`
(`llm-malformed`, `llm-slow`, `report-fails`) because:

- `llm-overloaded` is the required case: the LLM provider refusing calls or
  unreachable, so triage ends as "failed" and nothing routes the complaint.
- `triage-v2` is the most likely **self-inflicted** failure: it's the kind of
  change we would ship ourselves (a prompt update), and nothing in the
  gateway or infrastructure complains — it only shows up in output quality,
  which makes it the one most likely to go unnoticed without a runbook.
- `dispatch-short` is the failure that makes every other failure worse: the
  dispatch desk is where `llm-overloaded`, `triage-v2`, and ordinary
  unassigned complaints all end up. A runbook for it is really a runbook for
  "what happens when the safety net itself is short-staffed."
- `llm-malformed` and `llm-slow` are variations on the same provider-risk
  family as `llm-overloaded` (degraded quality / degraded latency rather than
  outright failure) and `report-fails` affects only the nightly batch report,
  not a live complaint — lower cost to Norvane Finance and to the regulator
  than the three above.

Copy `_template.md` for each runbook, named after the failure.
