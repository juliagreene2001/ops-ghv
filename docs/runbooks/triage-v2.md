# Runbook: new triage prompt uses the regulator's 2023 category names

## Detection

*Which alert fires, on which SLO, after how long: measured on our lab.*

This is silent at the infrastructure level — the LLM answers normally and
quickly, so `triaged-in-time` and `valid-triage` do not move. It shows up in
`reached-a-team` (output quality, known at once: the product the LLM names
no longer matches an entry in the routing table, so the complaint goes to
`unassigned`) and, for whatever slips through as a name that happens to
still match, later in `routed-right` (a team sends it back as not theirs).
[measure on lab: switch `triage-v2` on, time how long until `reached-a-team`'s
burn-rate alert fires, and separately how much `routed-right` degrades over
the following hour as teams send complaints back, with the date.]

## First check

- `docker compose exec gateway python -m lab.faults list` — confirm
  `triage-v2` is the active switch, not `llm-malformed` (which fails at the
  JSON level, not the category-name level).
- Check what changed: in the lab this is a fault switch, not a real deploy,
  but in production the equivalent first check is the triage prompt's
  version/commit and the routing table's own version — did one change
  without the other? `triage-v2`'s whole failure mode is a **version
  mismatch between the prompt's vocabulary and the routing table's**, not a
  broken prompt by itself.
- Look at the "Where triage sent complaints" dashboard panel for a jump in
  `unassigned` right after the change.

## Rollback

```
docker compose exec gateway python -m lab.faults off triage-v2
```

In production this stands in for reverting the prompt deploy (or updating
the routing table to the new names, whichever is faster to ship). Verify:
the `unassigned` share in "Where triage sent complaints" returns to its
usual level, and `reached-a-team` stops burning.

## The work done wrong in between

Complaints triaged while `triage-v2` was on and routed to `unassigned` are
not lost — they are visible (`outcome=unassigned`) and already reach the
dispatch desk's queue, unlike the `llm-overloaded` case. The work is: the
dispatch desk re-triages them by hand using the old (correct) category
names, and anything close to its deadline is prioritised. Complaints that
matched a name that *happened* to still resolve to a wrong-but-valid product
are harder: they were routed, not unassigned, and only surface when the
receiving team sends them back (`routed-right`) — those need a dashboard
check for a spike in `routing_sent_back_total` after the rollback, not just
a queue scan. [measure on lab: count `unassigned` and `sent back` complaints
during one timed run of `triage-v2`.]

## Re-evaluation or retraining trigger

This is a vocabulary problem, not a code bug: the fix is keeping the
prompt's category names and the routing table's keys in lock-step whenever
either changes (for example, the regulator issuing a new category list).
The trigger to treat this as a recurring risk rather than a one-off incident
is if it happens more than once — at that point the real fix is a shared,
versioned vocabulary the prompt and the routing table both read, so the two
cannot drift apart silently again.

## Degradation

Move to level 3 (keyword rules) only if the routing table itself cannot be
fixed quickly — rolling back the prompt change is almost always faster, so
this failure should rarely need degradation. If it does, the on-call
engineer decides, and it should last only as long as the rollback takes
(minutes, not hours): keyword rules are a worse fallback for this failure
than for `llm-overloaded`, since the underlying issue is a vocabulary
mismatch, not the LLM itself being unavailable.

## Last rehearsed

[measure on lab: run `docker compose exec gateway python -m lab.faults on
triage-v2`, watch the dashboard, write the date, how long until
`reached-a-team` alerted, and the `unassigned` count before rollback.]
