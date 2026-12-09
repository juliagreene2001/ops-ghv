# Runbooks

## Why these three failures

*The three failures most likely to hurt Norvane Finance, chosen from the lab's
switches: how likely each is, and what it costs when it happens, measured on
our lab with its date. One of the three covers the LLM provider refusing
calls or unreachable.*

| Failure | Runbook | How likely | What it costs (measured) |
|---|---|---|---|
| LLM provider overloaded/unreachable (`llm-overloaded`) | [llm-overloaded.md](llm-overloaded.md) | Highest: a third-party dependency we don't control; the required gap | [measure on lab] |
| New triage prompt breaks category names (`triage-v2`) | [triage-v2.md](triage-v2.md) | Self-inflicted, on our own deploys; silent (no error, just wrong routing) | [measure on lab] |
| Dispatch desk loses half its staff (`dispatch-short`) | [dispatch-short.md](dispatch-short.md) | A people failure; the desk is the catch-all for everything else going wrong, so it compounds | [measure on lab] |

Chosen over the remaining switches (`llm-malformed`, `llm-slow`,
`report-fails`) because: `llm-overloaded` is the required case; `triage-v2`
is the likeliest self-inflicted failure and the hardest to notice (no infra
alert, only output-quality); `dispatch-short` makes every other failure
worse, since `llm-overloaded`, `triage-v2` and ordinary unassigned
complaints all end up at the desk. `llm-malformed`/`llm-slow` are variants
of the same provider-risk family as `llm-overloaded`; `report-fails` only
affects the nightly batch report, lower stakes than a live complaint.

Copy `_template.md` for each runbook, named after the failure.
