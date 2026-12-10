# Defence speaking plan and evidence notes

This is a **proposed** allocation for Ali Vakof, Julia Greene and Marouane Housni. It does not record their acceptance, attendance or a completed rehearsal. Confirm the allocation together and time the handovers. Target **9 minutes**, leaving one minute before the course's ten-minute cutoff. Each member revises all four lessons, because the subsequent individual questions are not allocated by presentation role.

The presentation uses the saved PDF only. The optional [local exploration guide](live-demo.md) is preparation, not a live defence segment. The ten-slide deck is a rehearsal draft until the remaining runtime evidence and human reviews are reconciled.

## Timing

| Slide | Proposed speaker | Seconds | Cumulative |
|---|---|---:|---:|
| 1 — Cover | Ali | 10 | 0:10 |
| 2 — Report incident | Ali | 45 | 0:55 |
| 3 — Four SLOs | Julia | 55 | 1:50 |
| 4 — Burn and recovery | Julia | 55 | 2:45 |
| 5 — Real trace | Ali | 75 | 4:00 |
| 6 — Model comparison | Marouane | 55 | 4:55 |
| 7 — Groups and classification | Marouane | 60 | 5:55 |
| 8 — Operating model | Marouane | 65 | 7:00 |
| 9 — Maturity | Ali | 50 | 7:50 |
| 10 — Next action | Julia | 30 | 8:20 |

The planned content totals **8 minutes 20 seconds**, leaving 40 seconds for handovers within a nine-minute rehearsal target and one minute spare. These are planned timings, not measured rehearsal results.

## 1 — Opening

“We operated two teaching systems for the fictional Norvane Finance. This presentation focuses on the choices we made, what the measurements show, and what still needs human review.” Do not imply production banking readiness.

Source: [course presentation instructions](https://education.tangoai.fr/courses/operating-ai-at-scale/m05-review-and-defence/06-project-defence/presenting). Slide design follows the required six-part story rather than a tour of services. No service is launched or changed by the PDF build.

## 2 — Report failure

Read the timeline left to right. The fault was enabled for approximately 600 seconds. The 300-second scheduled report crashed twice, while its health scrape remained up. The saved output stayed unchanged in 34 checks. Removing the fault did not require a restart: the next natural report covered the backlog.

The impact is **1,217 unique records already answered by the second failed run whose reporting was delayed**. The first failure's cumulative 608 records are included in 1,217; do not add them. The successful output had **12 aggregate rows**, summing **1,794 complaint records**; **577** belonged to the normal interval after the second failure. This was local aggregate reporting, not proof of regulatory submission or delivery.

The original dashboard panel shows seconds since the last successful report. Its 420-second guide combines the verified 300-second schedule and 120-second execution allowance. It is not a new SLO or the report execution deadline. Sparse five-minute report windows could be undefined even before the first crash; never attribute every NaN to this fault.

The 95% report SLO allows 432 bad runs **if** the 300-second schedule runs uninterrupted for 30 real days: 30 × 86,400 / 300 × 0.05. Two failures consume 2/432 = **0.463% of that projected allowance**. This is not a measured month's burn.

Sources: [post-mortem](../postmortems/2026-12-10-report-fails.md), [receipt](../postmortems/evidence/2026-12-10-report-fails.json), [dashboard reasoning](../dashboard.md). Failure trace IDs: `3fa6a95bbe6167731cf0fd3085ac10f8`, `fc49552f681d9978b32d67972e5809a0`; recovery trace `151f24e6c02dfb0ad553c457ae0a7870`. All times on the slide are 10 December 2026 CET, rounded to the nearest displayed second. Actual exposure is bounded by the acknowledgement receipts, approximately 600.009–600.285 seconds.

Handover: “The worker being up did not mean the job was done. Julia will explain how we made those different outcomes explicit in our objectives.”

## 3 — Objectives

Spell out SLO once: service level objective. Read the four rows as separate questions. The first is a receipt-to-routing ratio and includes pending asynchronous work; a temporary drop is not by itself a census of completed requests slower than 60 seconds. Valid JSON is measured per recorded LLM attempt, not per unique complaint. Reaching a known team is not the same as reaching the correct team. The deadline objective only counts eligible payment-complaint deadlines as they mature.

The targets prioritize avoiding orphaned cases (99.9%) and prompt, valid routing (99%). The 96% deadline objective makes the lagging customer outcome visible but remains a project target, not a legal quota. It must not be used to approve harmful delay. In the compressed lab, 15 simulated days equals 15 real minutes.

The displayed budget is from **Ali's** 10 December 10:34 CET baseline, after 25 minutes continuous operation: `sum(rate(complaint_deadlines_total{psd2="yes"}[5m])) = 1.0338877909716173/s`. Multiply this by 2,592,000 seconds and 4% to obtain approximately 107,193. The constant traffic assumption must remain explicit. Do not mix this denominator with Julia's separate 9 December sample or claim thirty-day attainment.

Sources: [worksheet](../slos.md), [SLO definitions](../../slo/slos.py). The worksheet's exact query and denominator are authoritative. Objective choices are recorded in [ADR 0001](../adr/0001-slo-objectives.md).

## 4 — Burn and delayed recovery

Use the dated `triage-v2` rehearsal, not the course's illustrative incident. Around 13:15 CET, the observed reached-team five-minute SLI was 74.39%. With a 99.9% target, its five-minute burn was `(1 - .7439) / .001 = 256.1`. The fast page was observed, but its exact first firing timestamp and numeric one-hour burn were not captured.

Two windows keep sustained consumption and current activity together: >14.4 in both 1h and 5m, or >6 in both 6h and 30m. A long burn >1 in both 3d and 6h produces a ticket. The customer-deadline outcome is ticket-only in this project. The lab records alert states; it does not demonstrate a delivered external notification or a human secondary response.

Point to routing at 100% around 13:25, then the deadline outcome at 82.88% around 13:37. Rollback stopped the new routing damage; queued work and original deadlines still had consequences. The queue first observed empty around 13:44 is a later recovery observation. 82.88% is the lowest captured reading, not a proven incident-wide minimum.

Sources: [triage runbook, dated rehearsal](../runbooks/triage-v2.md). Recorded SLI query: `1 - slo:error_ratio{slo="reached-a-team",window="5m"}`. Alert query: `ALERTS{alertname="SLOBurn14_4x",slo="reached-a-team",alertstate="firing"}`. All observations on the slide are approximately timed five-minute windows on 10 December 2026.

Handover: “A queue and a deadline tell us the consequence. Ali will now show one actual complaint path that links the services.”

## 5 — Read the real waterfall

This is a native vector rendering of the actual **11 recorded Tempo spans**, not an architecture illustration. The timestamps, durations, names and parent identifiers come from the [reviewed answer receipt](../exercises/evidence/2026-12-10-retention-answer.json). The builder checks its complete-through-answer flag and all saved consistency checks. [build-manifest.json](build-manifest.json) preserves input hashes and derived chart data.

**Explain the broken scale before reading it:** the three column windows cover 0–0.5 seconds, 35.5–36.1 seconds and 563.85–563.95 seconds relative to the root span start. Blank gaps between columns are omitted time, not missing spans. Short events have visible hairlines; their printed durations preserve their actual magnitude. Blue marks are the two `messages.create` LLM spans; teal marks are the complaint and transport spans.

The complaint was received at **20:39:52.627 CET / 19:39:52.627 UTC**. Routing took 0.455 seconds. The agent opened the case around +35.6 seconds and the drafter finished at +36.013 seconds. The answer arrived around +563.892 seconds relative to the root start, at **20:49:16.517 CET / 19:49:16.517 UTC**, and was within the original deadline. The long interval is workflow waiting, not a nine-minute LLM call.

All four stage logs carry the same trace ID, their span IDs exist in Tempo, and the two LLM span IDs also exist in Phoenix. Phoenix has two LLM spans, not all eleven workflow spans. Full LLM content was verified locally but is excluded from this deck. This one complete case does not estimate whole-population trace retention or all-case correctness.

The light observation window closed at **20:42:49.985 CET**. The answer follow-up continued afterward; background credit work may overlap, so it is not an unloaded latency benchmark. The retention policy was configured and read back; this case does not prove a 24-hour expiry sweep or Docker stdout age deletion. For questions on the collection choice: [ADR 0002](../adr/0002-telemetry.md) keeps all traces and both LLM calls' full inputs/outputs for local diagnosis. The fixed 19:14:52.916–19:29:52.916 CET mystery window measured 20,700,140 incoming Tempo bytes, projecting 1.987 GB/day at that pace; this is intake, not disk size. All 1,020 qualifying slow-routing event traces were present, but every one was split from its receipt context. Keeping fragments did not guarantee a connected path. Full content also increases exposure, and loopback access is not named-user authorization.

Handover: “The evidence can explain a decision without exposing its raw text. Marouane will show how the same discipline changes our credit model decision.”

## 6 — Overall credit comparison

Explain AUC as ranking discrimination and OOF as out-of-fold predictions. The chart uses **pooled predictions from five fixed stratified folds over all 1,000 records**. It is not the mean of fold AUCs. The same recipes, data, splits, folds, thresholds and packages were used for baseline and candidate. The selected change removes `age`, `personal_status_sex` and `foreign_worker` together from both models' scoring inputs; it does not isolate each field's causal effect.

The GBM improves from .787 to .796 (+.009), while the scorecard decreases from .782 to .776 (-.006). The separate 200-row holdout decreases for both (.826→.808 and .810→.800). These mixed observations are the cost, not a significance or fairness finding. The plot's axis deliberately zooms to .75–.81; read the printed values, not the physical distance alone.

Both candidates accept 17 model inputs. The full 20-field form remains, and the three removed values live in a separate audit-only JSON group. That is a logical separation, not independent database permissions. All-row decision and reason tables include 800 training rows and must not be described as unseen-data estimates.

Sources: [measured comparison](../governance/sensitive-exclusion-comparison.md), [machine-readable comparison](../governance/evidence/2026-12-10-sensitive-exclusion/comparison.json), [baseline model card](../governance/model-card.md), [datasheet](../governance/datasheet.md). Baseline run 20:17:42–20:18:08 CET; candidate run 20:44:49–20:45:15 CET, 10 December 2026. Project policy was selected by Ali; independent release approval is separate.

## 7 — Groups and classification

Read the age 18–24 row: GBM OOF approvals rise 47.3%→52.0%, but bad outcomes among the approved cases rise 22.5%→24.4%. For the scorecard, that latter rate rises 25.3%→28.4%. More approvals do not automatically mean a better tradeoff. The foreign-worker subgroup is small (37 records, four bad outcomes), with no AUC reported; its approval fall must remain visible. The combined status-and-sex codes do not define a clean binary women-versus-men comparison.

The data is historical, oversamples bad outcomes, and lacks contemporary external validation. Excluding direct inputs does not remove proxies, prove causal fairness or establish current lending suitability.

The credit system's natural-person creditworthiness purpose falls under **AI Act Annex III 5(b)**. The learned scorecard serves the same purpose; being simpler or used as fallback does not remove that classification. The financial-fraud exception is a different purpose, not a general exemption for lending. Profiling also matters to Article 6(3). Ordinary complaint routing/drafting is not itself listed in Annex III on the stated facts, but a change to an essential-services decision purpose would require reassessment. This is the project's reasoned classification, not a production compliance claim.

Sources: [classification](../governance/classification.md), [measured groups](../governance/sensitive-exclusion-comparison.md); official [Annex III](https://ai-act-service-desk.ec.europa.eu/en/ai-act/annex-3) and [Article 6](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-6). Policy: [ADR 0003](../adr/0003-sensitive-attributes.md).

## 8 — Ownership and replacement

The selected arrangement separates business accountability, technical work and independent challenge. Julia is selected product owner; Ali covers model and platform functions; Marouane is selected governance lead. Their acknowledgements and actual reviews must be recorded. One person covering two functions does not create independent approval. Check actual involvement, including whether the proposed approver requested or implemented the change; appoint an authorized independent substitute or defer a normal release.

The selected action replaces the old scorecard with `scorecard-2026.11.1-no-sensitive`. Its work remains necessary at credit level 3 and for the loan-book batch consumer. Preserve historical artifact/audit meaning and verify both consumers before considering retirement complete. The policy also selects the corresponding GBM exclusion candidate. The isolated candidate runtime passed **63/63 assertions on eight manual applications** at **20:56:50–20:57:08 CET** on 10 December 2026. It verified strict input examples, actual PostgreSQL append/read/chain checks, both model versions and manual batch re-scoring of the non-empty seventeen-field book. These eight transport/persistence cases are not accuracy or SLO estimates. See the [runtime receipt](../governance/evidence/2026-12-10-sensitive-exclusion/runtime-receipt.json). Baseline promotion and independent human approval remain pending; successful candidate checks are not deployment approval.

A **separate baseline** level-3 drill on 10 December ran for a 60.022-second acknowledgement interval. The dated SQL at **21:09:54.431 CET** counted **113 baseline scorecard decisions: 67 approvals and 46 referrals**; **16 of those 46 referrals cited Personal status and sex**. The scorer itself had 24 declines, which level 3 converted into referrals before audit/release. Level 1 was acknowledged restored at **21:09:48.073 CET** and independently read back at **21:09:48.336 CET**. This demonstrates that the old fallback actually served decisions and why its ownership matters; it is not a quality estimate, a receipt-time cohort or promotion of the exclusion candidate. See the [dated drill and SQL bundle](../operating-model/evidence/2026-12-10-credit-baseline-drill/README.md).

Sources: [team](../operating-model/team.md), [RACI](../operating-model/raci.md), [inventory](../operating-model/inventory.md), [prepared review](../operating-model/reviews/2026-12-10-quarterly.md), [replacement ADR](../adr/0004-replace-credit-scorecard.md). Do not say the group held the review or completed a retirement before a dated record exists.

Handover: “This makes the remaining approval visible. Ali will show why we still score our weakest operating practice at zero.”

## 9 — Maturity

The course uses the minimum across six dimensions, not the average. Our assessment uses two explicit equally weighted checks per dimension. Each documented manual check receives .5; a missing check receives 0. Thus one manual and one absent check gives .25. This two-check aggregation is our convention, not a prescribed course scoring formula.

The vector is (.25, .25, .5, .5, .25, 0), so the minimum is 0. There is real complaint operation and reviewable measurement evidence. But a prepared review sheet is not a held review, and conditional replacement is not an executed retirement. Distribution and member acknowledgement are needed before describing this as a completed group assessment. Scripts running automatically do not earn score 1 for an organisational practice that has not been repeatedly verified.

Source: [maturity assessment](../operating-model/maturity.md), which preserves evidence and limitations for each check. Candidate runtime results can close technical subchecks when reconciled, but cannot create human participation or approval.

Handover: “The next step should raise that weakest practice. Julia will close with the decision we need to make together.”

## 10 — Next action

Hold the prepared portfolio review with actual participants. Compare the incident evidence, subgroup costs and downstream consumers. Record the accountable person's decision, including a legitimate deferral if approval or evidence is missing. Name owners and real follow-up dates, preserve audit history and verify served versions after any authorized release.

Under our assessment convention, one documented manual review would turn Review/retirement from (0+0)/2 to (.5+0)/2=.25. The minimum would then reach .25 only if the other manual records are distributed as required. The point is to complete the practice, not change its label.

Source: [maturity next action](../operating-model/maturity.md), [prepared quarterly review](../operating-model/reviews/2026-12-10-quarterly.md). End here; save technical detail for questions. Do not invent a meeting date, completed handover, human sign-off or runtime outcome.
