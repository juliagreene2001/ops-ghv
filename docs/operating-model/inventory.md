# What decides, and what consumes the decision

Inventory prepared **10 December 2026**. It combines source inspection, our complaint exercises, measured credit cards, an eight-application isolated candidate runtime check and explicitly labelled paper-only Norvane dossiers. **The longer baseline credit drill and its dated SQL inventory reconciliation are recorded below.** Offline card execution, isolated candidate checks and the continuously operated baseline are different evidence scopes.

Ali selected the **project policy** excluding `age`, `personal_status_sex` and `foreign_worker` from scoring in both credit models, with those fields retained separately for audit. The candidate versions are `gbm-2026.11.1-no-sensitive` and `scorecard-2026.11.1-no-sensitive`. Both served controlled applications in the isolated check below; neither has replaced the baseline serving project or received recorded independent human approval. The old scorecard is to be replaced after the release gates and independent review; preserve baseline artifacts and audit history.

The [team arrangement](team.md) assigns responsibility for the proposed operating model; it does not erase historical ownership gaps or establish member acceptance. Here, *product owner* means the specific product function, represented by the common AI product-owner role. Model quality and platform operation retain their own responsibilities in the [RACI](raci.md).

| ID / system | What decides or is reused | What it decides | Owner / finding | How found and current evidence | Dependencies / classification |
|---|---|---|---|---|---|
| **INV-01 Complaint triage** | LLM call or local stub, prompt/validation vocabulary and `ROUTING`; real-mode source default `claude-haiku-5-5` is not a verified live provider version. | Category and destination team. | Complaints product owner; model owner maintains quality. | [Triage](../../lab/triage.py), [LLM wrapper](../../lab/llm.py), [own triage-v2 observations](../runbooks/triage-v2.md). Local exercises used **stub mode**. | Receives gateway work; sends to a team or dispatch. Not listed high-risk on this purpose; see [classification](../governance/classification.md). |
| **INV-02 Complaint drafter** | LLM/stub plus prompt; returns text and source metadata. | A first reply draft, not verified customer delivery. | Complaints product owner; model owner maintains quality. | [Drafter](../../lab/drafter.py), [L02 exercise](../exercises/2026-12-10-l02-ex1.md). Agents and final answers are simulated by [world](../../lab/world.py). | Depends on triaged record, provider and template fallback; Article 50/privacy checks remain. |
| **INV-03 Complaint keyword fallback** | Human-written keyword [rules](../../lab/rules.py), used by triage at level 3. | Category and route without the LLM triage call. | Complaints product owner; model owner validates rules. | [Triage fallback source](../../lab/triage.py), [degradation policy](../degradation.md). Listing its source does not establish measured fallback quality. | A behaviour-changing operational component, even if not a learned AI model. Wrong-team risk and manual downstream load remain. |
| **INV-04 Complaint template fallback** | Fixed template at level 2+ or drafting failure. | Draft wording with complaint issue inserted. | Complaints product owner; model owner owns text quality. | [Template/source branches](../../lab/drafter.py), [provider-failure runbook](../runbooks/llm-overloaded.md). Human editing is an intended workflow, not demonstrated approval. | Replaces the drafting call; does not fix a triage vocabulary mismatch. |
| **INV-05 Credit primary model** | Measured baseline `gbm-2026.11.0`; selected-policy candidate `gbm-2026.11.1-no-sensitive`, thresholds and reason logic. | Repayment score, approve/refer/decline and reasons. | Credit model owner; product owner owns lending purpose. | [Own baseline card/provenance](../governance/model-card.md), [pinned baseline scorer][credit-scorer], [candidate runtime receipt](../governance/evidence/2026-12-10-sensitive-exclusion/runtime-receipt.json): four candidate decisions persisted at level 1. [Baseline SQL](evidence/2026-12-10-credit-baseline-drill/inventory-after.txt) identifies `gbm-2026.11.0`; candidate release review remains pending. | Form units/features, decider, letters, audit and loan book. Annex III 5(b) high-risk for intended credit use. |
| **INV-06 Credit scorecard fallback** | Measured baseline `scorecard-2026.11.0`; selected replacement `scorecard-2026.11.1-no-sensitive`, learned logistic regression at level 3+. | Same credit assessment; decider converts declines to referrals at level 2+. | Course initial finding: **nobody**. Selected operating model assigns credit model owner; member acceptance/review pending. | [Own baseline scorecard output](../governance/evidence/2026-12-10-l03-baseline/scorecard-card.txt), [pinned baseline scorer][credit-scorer] and [decider][credit-decider]. [Isolated check](../governance/evidence/2026-12-10-sensitive-exclusion/runtime-receipt.json) persisted four candidate level-3 decisions; [Baseline drill/SQL](evidence/2026-12-10-credit-baseline-drill/README.md) records 113 original-scorecard audit rows; independent release review remains open. | A separately evaluated model, not an exemption because it is fallback. Same high-risk purpose; also used by the batch endpoint. Preserve the credit level-3 capability with the reviewed replacement; this does not change the complaint ladder. |
| **INV-07 Nightly loan-book re-scoring** | `/score_batch` on whichever credit model the scorer selects. | Aggregate at-risk share of the stored approved loan book. | Credit model owner, with credit product owner for intended use. | [Pinned batch source][credit-batch]; [isolated candidate check](../governance/evidence/2026-12-10-sensitive-exclusion/runtime-receipt.json) manually ran one successful pass on two entries at level 1 and four at level 3, each with seventeen scoring inputs. Nightly scheduling/matured outcomes are not established by that check. | Undeclared-consumer risk: changes with active credit model. Inventory as a consumer, not an additional trained artifact; assess altered purpose if it begins deciding individual treatment. |
| **INV-08 Card-fraud holds** | `fraud-2024.03`, described as trained in March 2024. | Scores card payments; threshold holds a payment and prompts contact. | **Nobody since June 2025 in the course dossier.** Card-fraud product/model ownership has not been operationally established by this project. | [L04 demo paper dossier][dossier]. No executable model, local card, validation or serving evidence. | Collections is a hidden consumer. Fraud detection is excepted from Annex III 5(b) for that stated purpose; do not extend the exception automatically to a new consumer/use. |
| **INV-09 Collections prioritisation** | Reuses the fraud score; no separately identified model/version. | Which overdue customers are called first. | **Not documented in dossier**; collections product-owner function must accept responsibility before a replacement is approved. | [L04 hidden-consumer finding][dossier]. Paper dependency, not observed traffic. | Depends on INV-08. Classification and effects on people need a distinct assessment; retiring fraud does not by itself provide a safe alternative input. |
| **INV-10 Customer chatbot** | Unspecified provider LLM reading product pages. | Product/fee answers; no credit decision in dossier. | Digital-channels product owner in the course scenario; no actual student acknowledgement claimed. | [L04 demo paper dossier][dossier] says launched in 2026 and discloses AI interaction. No interface/model/version/notice verified by us. | Provider/version/retirement dependency. Not listed high-risk on described purpose; disclosure and personal-data checks remain. |

[credit-scorer]: https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/lab/scorer.py
[credit-decider]: https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/lab/decider.py
[credit-batch]: https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/lab/batch.py
[dossier]: https://education.tangoai.fr/courses/operating-ai-at-scale/m04-operating-model/04-platform-team-and-review-cadence/demo-guide

The gateway/schema, router, decision thresholds, letter templates, audit store, scheduled complaint report and human/manual desks are supporting assets or dependencies. Their changes follow the same [change workflow](change-workflow.md); not being an extra learned model does not remove them from change control. In particular, complaint level 4 means manual dispatch while credit level 4 means manual review; neither status proves a person completed the work.

## Reconcile declarations against the credit audit trail

**Completed bounded candidate check:** `ops-ghv-l03-sensitive-runtime`, **20:56:50–20:57:08 CET on 10 December**, recorded **63 passing assertions across eight applications**: one high-score pair and one low-score pair per model, with the three audit-only values changed within each pair. The real PostgreSQL rows showed unchanged probability/decision/reasons within each pair and distinct seventeen-input/three-audit-field groups. Candidate versions were observed in the scorer and saved decisions; audit chain verification and the audit reader passed; manual batch passes processed the nonempty loan book. Level 1 was restored, with no load generator or injected fault. [Plan, checks and reviewed receipt](../governance/evidence/2026-12-10-sensitive-exclusion/runtime-receipt.json)

The eight deliberately selected cases are transport/persistence checks, not accuracy, SLO or matured-loan estimates. Logical field grouping is not a separate database permission boundary. This candidate check did not replace the baseline project. The separate course-required baseline inventory query after the longer drill follows.

**Completed own-run observation:** after more than twenty minutes of verified baseline operation, the level-3 control was requested at **21:08:47.770938 CET**, acknowledged at **21:08:48.051417**, and restoration was acknowledged at **21:09:48.073460**, with level 1/all-faults-off read back at **21:09:48.335959**. The requested interval was 60.001068 seconds; independently cached controls mean this is not exact first/last scorecard use. The [reviewed drill receipt](evidence/2026-12-10-credit-baseline-drill/receipt.json) identifies the pinned baseline project/source/image and successful cleanup. No early abort was recorded.

The [query](evidence/2026-12-10-credit-baseline-drill/inventory.sql) ran after rollback at **21:09:54.431342 CET on 10 December 2026** (20:09:54.431342 UTC). The baseline SQL had no scorecard rows before the drill and **113** afterwards. They comprise **67 approvals and 46 referrals**; **16 of those 46 referrals** cite Personal status and sex. Raw scorer counters were 67 approve/22 refer/24 decline: level 3 inherits the conversion of declines into referrals. The unfiltered **2,485 GBM rows** include earlier baseline history. Audit-chain verification reported 2,598 intact decisions/zero erased; a subsequent scoring-counter sample recorded eleven new GBM events after rollback. These are audit and scoring populations, not a receipt-time cohort or future-loan outcome estimate.

```sql
SELECT now() AT TIME ZONE 'UTC' AS observed_at_utc;

SELECT model_version, count(*),
       round(avg((decision = 'approve')::int), 3) AS approve,
       round(avg((decision = 'refer')::int), 3) AS refer,
       round(avg((decision = 'decline')::int), 3) AS decline,
       min(recorded_at), max(recorded_at)
FROM decisions
GROUP BY 1
ORDER BY 1;
```

| Reconciliation item | Status / rule |
|---|---|
| Dated raw query output | [Own before/after SQL and command times](evidence/2026-12-10-credit-baseline-drill/README.md), 10 December 2026; unchanged after output below. |
| Declared models | Baseline GBM and scorecard artifacts measured offline; selected-policy candidates `gbm-2026.11.1-no-sensitive` and `scorecard-2026.11.1-no-sensitive` observed only in the distinct controlled runtime above. |
| Observed baseline serving versions | `gbm-2026.11.0` and `scorecard-2026.11.0`, matching INV-05/06 and the pinned baseline. The candidate project's eight rows/versions are separate and do not appear in this baseline query. |
| Scope of counts | The unfiltered query spans retained audit rows, not automatically one drill. State retained-history boundaries; add a separate interval query if attributing counts to exposure. |
| Referral interpretation | At level 3 the decider changes declines to referrals. A zero audit decline share is not proof that the raw scorecard would never decline. |
| Completeness limits | The normal trail omits level-4 manual exits and cannot describe a decision that failed to append. Reconcile manual/error cases separately; do not infer no usage from no row. |

### Dated SQL output — unchanged

The timestamps in this command output are UTC; the observation above is CET. This unfiltered query spans retained baseline history.

```text
      observed_at_utc       
----------------------------
 2026-12-10 20:09:54.431342
(1 row)

    model_version    | count | approve | refer | decline |               min                |               max                
---------------------+-------+---------+-------+---------+----------------------------------+----------------------------------
 gbm-2026.11.0       |  2485 |   0.645 | 0.155 |   0.200 | 2026-12-10T19:48:10.505415+00:00 | 2026-12-10T20:09:54.133738+00:00
 scorecard-2026.11.0 |   113 |   0.593 | 0.407 |   0.000 | 2026-12-10T20:08:50.075348+00:00 | 2026-12-10T20:09:46.364191+00:00
(2 rows)

 citing_sex_status | referrals 
-------------------+-----------
                16 |        46
(1 row)
```

Provider retirement dates remain **unverified for actual configured suppliers**. The lecture's dated examples are not current supplier notices or evidence that our stub exercised a hosted model. Before real-provider use, capture the exact provider/model, supported version, checked notice URL/date and migration owner.

## Review and completion gate

Every ID appears on the [prepared quarterly review](reviews/2026-12-10-quarterly.md). The dated own-run SQL observation after the fallback drill is now attached. Relevant-owner review, actual member acceptance and peer-review evidence remain open; the technical result does not fill those fields.

Sources: [L04 inventory and portfolio sections](https://education.tangoai.fr/courses/operating-ai-at-scale/m04-operating-model/04-platform-team-and-review-cadence/), [project requirement](https://education.tangoai.fr/courses/operating-ai-at-scale/m04-operating-model/04-platform-team-and-review-cadence/project). The fraud/chatbot dossiers are fictional course facts, not host-company systems.
