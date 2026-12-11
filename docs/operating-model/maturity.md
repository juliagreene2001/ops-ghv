# Operational maturity — 11 December 2026

**Current minimum: 0, in Review and retirement.** We have exercised complaint operations and collected reviewable evidence, but have not recorded a held portfolio review or an executed model retirement/replacement. A prepared review sheet and an accepted policy do not complete those activities.

This assesses the fictional Norvane portfolio represented by our project, not the readiness of a real bank or just the complaint dashboard. Its scope includes complaint models and fallbacks, credit models and the batch consumer, and the explicitly paper-only fraud/collections/chatbot dossiers in the [inventory](inventory.md). Runtime evidence is from our attended local lab; agent-assisted operation is not independent human approval or a repeatedly operating organisational control.

## Rule and evidence boundary

The [course's six dimensions and scoring rubric](https://education.tangoai.fr/courses/operating-ai-at-scale/m04-operating-model/04-platform-team-and-review-cadence/#9-the-operational-maturity-assessment) give a practice **0** when absent, **0.5** for manual execution with documented, shared results, and **1** when a system performs the test repeatedly and automatically. The overall level is the **minimum**, not the mean of the six dimensions.

Each dimension receives one course score. The evidence below supports a manual practice at 0.5. A score of 1 requires repeated automated verification of that practice. The team will review these working scores at the portfolio session.

## Six dimensions

| Course dimension | Score | Evidence for this score |
|---|---:|---|
| Inventory and ownership | 0.5 | The [inventory](inventory.md) lists ten entries, responsible roles and the batch dependency. The team checked the active fallback with a manual SQL query. Owner acknowledgements remain open. |
| Change and release | 0.5 | The [L02 stack import](https://github.com/juliagreene2001/ops-ghv/pull/3) has a member review and merge. The [change record](change-workflow.md) also identifies an earlier rollback with missing approval. |
| Reliability | 0.5 | The [provider rehearsal](../runbooks/evidence/2026-12-10-llm-overloaded.md) followed 13 failed complaints to their original deadlines. Three were timely and ten were late. |
| Observability | 0.5 | The team manually followed [one trace through answer](../exercises/evidence/2026-12-10-retention-answer.json) and recorded a [separate propagation failure](../exercises/2026-12-10-l02-ex1.md). |
| Governance | 0.5 | The [credit comparison](../governance/sensitive-exclusion-comparison.md) and [eight-case audit check](../governance/evidence/2026-12-10-sensitive-exclusion/runtime-receipt.json) document manual assessment. Independent release review is pending. |
| Review and retirement | 0 | The [portfolio sheet](reviews/2026-12-10-quarterly.md) records nine agreed improvements and one conditional replacement. The scheduled session still needs attendance and shared minutes. |

The five manual practices score 0.5. Review and retirement sets the portfolio minimum at **0**.

## What the actual observations support

- **Recovery can lag rollback.** The triage-v2 runbook records the dispatch queue first observed empty around 13:44 CET, after routing recovered earlier. The captured overload cohort later finished with **13 answered: 3 timely and 10 late**, with original receipt/deadline values preserved. The cohort was not a complete transactional census of every incident complaint. These observations support the recovery procedure, not a claim that every historic case or deadline was repaired.
- **A scheduled report recovered without restarting its worker.** The [report incident](../postmortems/2026-12-10-report-fails.md) records two failures followed by the natural successful catch-up at **20:14:23.409 CET**. Local aggregate coverage is not external regulatory delivery, and the projected monthly budget is not measured 30-day attainment.
- **Store preservation and continued tracing were checked.** The successful retention pause ran **20:39:03.741–20:39:51.853 CET** (about **48.112 seconds**) after two restored preparation failures. Cold-copy/restored manifests matched; the historical sample remained available and Phoenix read back a one-day hourly policy. The fresh sample joined logs and Tempo/Phoenix LLM spans through drafting; a [later same-complaint check](../exercises/evidence/2026-12-10-retention-answer.json) verified the complete path through answer. That later check may overlap background credit work and is not an unloaded performance baseline. These facts do not prove a completed expiry sweep, all-case trace completeness, 24-hour Docker-log deletion or seven-day raw-export deletion. [Activation](../exercises/evidence/2026-12-10-retention-activation.json), [initial light-window sample and limits](../exercises/evidence/2026-12-10-retention-telemetry.json)
- **Credit evaluation and bounded runtime checks are measured.** The baseline cards report pooled five-fold OOF AUC **0.787 for GBM** and **0.782 for the scorecard**; the [candidate comparison](../governance/sensitive-exclusion-comparison.md) preserves the new results separately. The isolated candidate check at **20:56:50–20:57:08 CET** passed **63 assertions across eight applications**, including real PostgreSQL decisions, audit-only field separation, chain/read checks, both model identities and two manual batch passes. This is not a population accuracy or SLO result, a live erasure test or an independent human review. The separate [baseline drill/SQL](evidence/2026-12-10-credit-baseline-drill/README.md) is now complete: 113 original-scorecard audit rows, verified level-1 restoration and a subsequent eleven new GBM scoring events. The 2,485 GBM audit rows span retained history; neither count is a receipt cohort or model-quality estimate. [Runtime receipt](../governance/evidence/2026-12-10-sensitive-exclusion/runtime-receipt.json), [inventory](inventory.md)

## First action, then the next improvement

**First raise the zero:** conduct the first portfolio review using the prepared sheet, available evidence and the selected role arrangement. Record who actually participated, which decisions each accountable person made, the outstanding risks, owners and real follow-up dates; distribute the result. If somebody did not participate or cannot independently approve a change, record that and use the [separation rule](team.md#on-call-and-approval-are-different-responsibilities). Do not fill an approval field on their behalf. The review may decide to defer a release; that is still a review outcome.

Once the team holds the review, records its decisions and shares them, review and retirement can score **0.5** for the manual review. With the other scores confirmed, the portfolio minimum would rise to **0.5**. Executing a model retirement is a separate follow-up.

**Next improve the new weakest dimensions together:**

1. **Inventory and ownership:** use the completed dated baseline SQL reconciliation and candidate/batch evidence in an actual owner review; record acceptance and resolve the fraud/collections ownership/dependency unknowns. Keep unverified systems visible until resolved.
2. **Change and release:** complete one real normal-change record with the tested version, requester/implementer separation, independent approval, deployment and delayed verification. The selected credit-scorecard replacement is a concrete candidate; selection alone does not close it.
3. **Governance:** extend the completed eight-case audit/API check to audit completeness including error/manual exits, schema meaning and a meaningful review/appeal workflow in the lab. Keep the measured candidate comparison and actual independent review distinct. Do not equate excluded sensitive inputs with absence of proxy effects or legal compliance.
4. **Review and retirement:** after its gates pass, replace the old credit scorecard, verify level-3 and batch consumers use the intended new version, preserve audit/artifact history, and record the disposition and rollback policy. Fraud retirement is not the selected action.

These are completion conditions, not claimed events or scheduled appointments. The product owner is accountable for the portfolio review/retirement decision; the model owner supplies quality evidence; the platform engineer verifies active operation; the risk/governance lead supplies independent challenge and the relevant retraining approval. Apply the [RACI](raci.md) to actual involvement, especially because Ali holds both technical roles.

Only after manual coverage and participation are established should we seek score 1 by repeatedly verifying inventory drift, approval gates, SLO/recovery checks, trace completeness/expiry and audit integrity, with visible failures and owners. Automating an incomplete practice would leave its missing evidence unresolved.

Source: [L04 maturity deliverable](https://education.tangoai.fr/courses/operating-ai-at-scale/m04-operating-model/04-platform-team-and-review-cadence/project#6-the-maturity-assessment-in-docsoperating-modelmaturitymd). This is a dated self-assessment of available project evidence, not a certification or the course's illustrative Norvane scores copied as our result.
