# Degradation hierarchy

*The four levels, from full service to everything at the dispatch desk.
Measurements retain their original dates; policy choices and estimates are
identified separately.*

Policy update, 2026-12-10: use the fault diagnosis to choose a fallback, then
review it at the earliest budget, queue, deadline, telemetry or time guard.
The on-call team switches levels manually.

| Level | What runs | What is lost (measured) | Go down to it when | Never use it for | Who decides | How long at most |
|---|---|---|---|---|---|---|
| 1 · Full service | LLM triage, LLM drafts | nothing | — | — | — | — |
| 2 · Template drafts | LLM triage; fixed-template drafts | draft personalisation; measured 2026-12-09 (2 min, level 2, normal traffic): `drafts-fast` read 100% because templates are instant, so the latency SLI stops distinguishing draft quality at this level | A drafter-only latency or failure problem (`drafts-fast` burning) that does not touch triage | An LLM-provider outage affecting triage (`llm-overloaded`) or a triage vocabulary mismatch (`triage-v2`) — level 2 still calls the LLM for triage | Primary on-call | See [fallback time limits](#fallback-time-limits-and-earlier-intervention). Exit after drafter health is verified; inspect template usefulness as well as latency. |
| 3 · Keyword rules | Rule-based triage (62.7% right against the dataset's true label, `lab/rules.py`); fixed-template drafts (`lab/drafter.py` uses templates at every level ≥ 2) | draft personalisation plus routing accuracy — measured 2026-12-09 (3 min, level 3, normal traffic): `routed-right` dropped from 100% to 92.9%; this short window mixes routing populations and delayed sendbacks, so it is not dataset accuracy; `reached-a-team` stayed 100% | A confirmed LLM-provider availability failure that cannot promptly be rolled back | A vocabulary/routing-table mismatch (`triage-v2`) — roll back the prompt at level 1; rules introduce a different quality loss | Primary on-call | See [fallback time limits](#fallback-time-limits-and-earlier-intervention). Verify provider health before returning to level 1; follow existing failed records separately. |
| 4 · Everything to the desk | No automated classification (the triage worker sends every complaint to the dispatch desk); fixed-template drafts (`lab/drafter.py` at level ≥ 2) | all routing automation and draft personalisation — measured 2026-12-09 (2.5 min, level 4, normal traffic): desk queue jumped from 43 (baseline) to 368 (`dispatch` outcome rate ~1.0/s, `desk-queue-short` failing throughout) | LLM and rules routing are unusable, but the worker's dispatch path is working; the group has checked a staffed desk and a recovery plan | A stopped triage worker, a dispatch capacity problem (`dispatch-short`), or an attempt to improve routing quality — the level switch neither restores a worker nor adds desk capacity | Whole group; the scenario's operations lead owns capacity decisions | See [fallback time limits](#fallback-time-limits-and-earlier-intervention). Watch queue growth continuously; restore a verified routing path as soon as possible. |

## Fallback time limits and earlier intervention

We set these lab drill limits on 10 December 2026. They’re provisional.

In a planned drill,
the lab limit ends the exposure. In the company scenario, the times below
tell the team when it must review the fallback or get approval to continue.
Start the clock when the system enters the fallback. Act sooner if complaints
are at risk.

| Fallback | Maximum planned lab drill | Company scenario |
|---|---|---|
| 2 · Template drafts | **5 real minutes** | Get group approval before continuing past **24 hours**. Check draft quality even when drafts arrive on time. |
| 3 · Keyword routing | **2 real minutes** | Review with the group by **4 hours**. If still using keywords by **12 hours**, start a formal incident review or switch providers. Follow up on complaints that failed or were sent back. |
| 4 · Manual dispatch | **30 real seconds** | The whole group authorizes entry and reviews the desk within **30 minutes**. Watch the queue continuously and act sooner if the desk cannot keep up. |

The [on-call charter](on-call-charter.md#escalation) still calls for the
secondary after 15 minutes without acknowledgement or 30 minutes without
resolution in the company scenario. Involve them even if the group review
for the fallback is due later.

These short initial intervals keep a review within the lab's 15-minute
complaint promise and make it progressively more frequent as routing
automation is removed. That is a starting rationale, not a proven safety
margin: complaints may already be old, and customer impact can arrive
after the fallback ends. Record the chosen limit and earlier abort
conditions before starting each planned drill.

One simulated business day is one real minute: a complaint's original
15-day promise is 15 real minutes. The SLO period remains **30 real days**,
and the alert windows are not compressed. Production operating limits need
a separate capacity and deadline justification; these lab intervals must
not be copied into a production policy as days.

For a planned drill, reaching its limit ends the injected exposure. Remove
the deliberately injected fault, verify the restored path, and return to
the appropriate healthy level. Recover sooner whenever possible. A timer
does not prove the provider is healthy and does not authorize resetting
complaint deadlines or re-submitting work.

During an unresolved lab outage, a guard or elapsed review interval requires the
secondary immediately and a recorded recovery or continuation decision.
Do not blindly restore a broken dependency or automatically go to the next
level. Continuation requires group authorization, an owner, evidence of
the alternatives and a next review no later than the same level's interval.
Level 4 also needs an explicit capacity action; extra staff cannot be
assumed. This is an escalation exception, not evidence that a longer
duration is safe. Keep total incident time and loss across level changes.

Act at the **first** of these conditions:

- **Budget:** a relevant paired-window burn alert fires, a relevant budget
  is exhausted, or a separately agreed incident allowance is reached.
  Record alerts already present at entry; a new observation is not proof
  of a new cause. Existing exhaustion requires review before a planned
  drill, not another allowance. Assess each SLO separately.
- **Queue:** the desk reaches **50 or more**, or measured growth predicts
  reaching 50 before the next check and intervention. Do not wait for the
  five-minute queue window or a burn alert. Start a planned level-4 drill
  with an empty desk and confirmed normal capacity; shorten or stop if
  this condition cannot be maintained safely.
- **Deadline:** an affected unanswered complaint has insufficient time
  for its estimated queue wait, downstream processing and intervention,
  or a new breach is observed. Inspect original `due_at` values; the
  business SLI only records outcomes after deadlines arrive. Missing
  records or unmeasured processing headroom mean **unknown**, not safe.
- **Evidence:** expected telemetry or active traffic disappears, or the
  operator can no longer observe the drill. End planned exposure and
  investigate; absent or `NaN` series are not zero harm.
- **Time:** the agreed review interval expires, even when the visible
  indicators remain green. Level 2 loses unmeasured draft quality; levels
  3 and 4 can make headline routing indicators look healthy or undefined.

At the configured 2 complaints/s and nominal desk capacity 0.2/s, level 4
could add about 1.8 queued complaints/s: 50 from empty in about **28 seconds**.
This is a constant-rate estimate, not a new measurement. The queue guard
can therefore require intervention before even a short review timer.

## How error budgets constrain the decision

There is no combined platform budget. Attempts, complaints, requests,
report runs and queue windows have different denominators. For each
relevant SLO record its objective, eligible population, observation
coverage, budget position at entry and additional loss during the incident.
Switching levels does not reset the incident's consumption.

No fixed percentage of a monthly budget is automatically allocated to an
incident. Existing paired-window alerts remain escalation inputs: 14.4x
over 1h/5m, 6x over 6h/30m, and 1x over 3d/6h, with the current per-SLO
page/ticket settings. Their 2%, 5% and 10% interpretations describe alert
windows, not permission to stay degraded until that much is lost. More
than 20% of any budget, or a platform-caused legal deadline breach,
requires a post-mortem under [the charter](on-call-charter.md); neither
trigger replaces the earlier guards above.

A planned experiment may add a smaller, explicit spending allowance after
its baseline and expected impact are measured. State whether it is a
fraction of the **full** budget or of the **remaining** budget, and record
its denominator and rationale before the experiment. No allowance means
no additional spending permission; use the existing alerts and direct
guards, and do not claim a percentage-based stopping guarantee.

For a fixed projected event allowance, use additional bad events divided
by that allowance's full-budget denominator. A rough forecast is:

```text
burn = observed bad fraction / (1 - objective)
time to spend fraction a of the full budget ≈ a × 30 real days / burn
```

This assumes stable burn, current eligible-event traffic matching the
reference traffic, and a fixed allowance. For fraction f of the remaining
budget, with remaining fraction r of the full budget, a = f × r. If traffic
changes, re-estimate from the remaining bad-event allowance and the current
bad-event rate, subtracting what this incident has already spent. Use
observed counts where possible; Prometheus `increase`
is an extrapolated estimate, not an exact complaint count.

Example, not a policy setting: with the 96% objective and 100% bad outcomes,
burn is 25x. Spending 1% of a projected full 30-day budget would take about
17.28 minutes under those assumptions, longer than the lab's complete
15-minute complaint promise. Budget arithmetic cannot establish deadline
safety.

The Grafana `Error budget left (30-day window)` panel uses the history
actually retained, not a measured full month. The lab retains seven days
of Prometheus data, and may have run for less. Do not mix changes in that
panel with the monthly traffic projections in [slos.md](slos.md).
`desk-queue-short` counts sampled windows, not bad complaints;
`routed-right` compares delayed sendbacks with current routing traffic,
not a matched cohort. Their ratios need those interpretations, especially
just after a level change.

## Checks and incident record

Use the [read-only fallback checks](fallback-checks.md) for queue depth,
throughput, original deadlines and current alerts. At entry and every
review, record:

- observation time, incident start, level entry time, primary/secondary;
- diagnosed cause, chosen level, and the verified recovery action;
- relevant SLOs, existing alerts, budget coverage and any additional
  allowance explicitly chosen for this experiment;
- desk depth/growth, actual throughput, affected IDs and minimum remaining
  deadline, downstream reserve and its evidence or uncertainty;
- next review time and the first guard reached, action taken, owner;
- after rollback, the affected records' eventual answers and original
  deadline outcomes, including late or missing records.

An empty desk or cleared alert does not establish that every affected
complaint was answered. Keep following the cohort and delayed sendbacks
after the level is restored.

From the level-3 run: `lab/rules.py`'s `classify()` always
returns a mapped team (falls back to "Checking or savings account" if no
keyword matches), so it never produces an `unassigned` outcome —
`reached-a-team` stayed at 100% the whole time. Level 3 trades "some
complaints silently go to the wrong team" (caught later by `routed-right`)
for "nothing is ever left unrouted". At level 4, sending work promptly to
dispatch can still satisfy triage latency while `dispatch` outcomes are
excluded from `reached-a-team` and `routed-right`. Neither level's green
headline indicators establish safe customer outcomes.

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


## Credit platform — separate selected hierarchy

This section concerns the separate credit lab. The complaint hierarchy,
measurements and its two-minute level-3 review limit above remain unchanged;
they do not define a duration for credit decisions.

On 2026-12-10 Ali accepted the project policy in
[ADR 0003](adr/0003-sensitive-attributes.md) and the conditional scorecard
replacement in [ADR 0004](adr/0004-replace-credit-scorecard.md). The target
models are `gbm-2026.11.1-no-sensitive` and
`scorecard-2026.11.1-no-sensitive`, with seventeen scoring inputs and separate
audit-only fields. Their offline measurements and fitted checks passed.
The isolated candidate runtime passed 63/63 checks on eight manual
applications, including real audit persistence and both model paths;
independent human approvals and the actual serving switch remain separate
gates. The baseline runtime is unchanged. See the [runtime receipt](governance/evidence/2026-12-10-sensitive-exclusion/runtime-receipt.json). The baseline image is retained for the L04 inventory
exercise; a policy choice is not evidence that it has already been replaced.

| Credit level | Selected behavior after the release gates | What it loses or still needs | Who decides |
|---|---|---| --- |
| 1 · Full service | The seventeen-input GBM scores; validated forms still collect twenty fields; every released decision is audited | Group disparities, proxies and historical-data limitations remain; monitor measured quality, not just latency | Product owner approves the normal release. Platform verifies the restored model. |
| 2 · No automatic refusal | The same GBM scores, but declines become referrals before the letter and audit/release | Automatic refusal is lost; a referral is not evidence of completed human review | On-call platform engineer invokes the incident fallback and consults risk on customer impact. |
| 3 · Reviewed scorecard fallback | The seventeen-input scorecard replaces the GBM; declines still become referrals | Measured pooled OOF AUC is 0.776 versus its old baseline 0.782; group costs remain. Both models share the scorer service and other dependencies, so this is not protection against every platform outage | On-call platform engineer invokes the approved fallback. Deploying a new scorecard requires the separate retraining and release approvals. |
| 4 · Manual review | The decider releases no automated credit decision and marks the application for manual review | No model decision or actual human staffing is supplied by the switch; the latency SLI counts prompt manual referral without proving that a human resolved the application | On-call platform engineer directs the incident. Product owner confirms a staffed manual path with risk and governance. |

Nightly re-scoring consumes the active credit model, so its image and
seventeen-field book contract must change with the scorer/decider. The
experiment rejects old twenty-field book entries; it does not silently
migrate or erase a populated book. Verify that compatibility and the audit
formats before rollout, and verify actual model versions rather than
inferring the served model from the numeric level alone.

The [dated baseline inventory drill](operating-model/evidence/2026-12-10-credit-baseline-drill/README.md)
completed on 10 December 2026 after a verified twenty-minute warm-up.
Level 3 was requested at **21:08:47.770938 CET** and level 1 restoration
was acknowledged at **21:09:48.073460 CET**; the request-to-restore-request
interval was 60.001068 seconds. These command bounds are not exact served
model times. The course specifies no minimum drill duration; its demo uses
about three and a half minutes. The bounded run produced **113 baseline
scorecard audit rows**, restored level 1 with all faults off, verified the
audit chain and observed the GBM counter increasing afterward. This used
the original baseline, not promotion of the exclusion candidate. Sampled
queue and error counters stayed zero; that does not prove all accepted
applications or future loan outcomes completed. This classroom exposure
is not a permanent credit operating limit or a transferred complaint-platform
allowance. Future drills still end earlier for observation loss, failed
audit writes, pipeline errors or the agreed queue guard, and keep inherited
startup alerts separate from new effects.

Model retraining approval belongs to the AI risk and governance lead;
normal serving release approval belongs to the AI product owner. The Model
Owner and AI platform/reliability engineer perform their respective work.
Actual independent approvals and member acknowledgement must be recorded;
assigned titles alone do not establish them. If automated credit paths are
unusable, a capacity/oversight decision is needed for manual review rather
than an automatic return to an unhealthy dependency.
