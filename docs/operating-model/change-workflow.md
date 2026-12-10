# How a change reaches service

Status: **proposed operating procedure, 10 December 2026**. It uses the role mapping selected by Ali in [team.md](team.md) and [raci.md](raci.md). It does not record Julia's or Marouane's acceptance or approval of a particular change. The two incident records below distinguish observed events from the controls we would require before a future release.

A prompt, routing table, form, unit, threshold, model, fallback or retention setting is a change when it can alter system behaviour. We follow the course's six verbs: **recorded, tested, assessed, approved, implemented, verified**. DORA Article 9(4)(e) requires controlled change management; Regulation (EU) 2024/1774 Article 17 adds independent approval, documented scope and recovery, and retrospective assessment/approval of emergency changes. [DORA](https://eur-lex.europa.eu/eli/reg/2022/2554/oj/eng), [technical standard, Article 17](https://eur-lex.europa.eu/eli/reg_del/2024/1774/oj/eng)

## The risk assessment chooses the lane

| Lane | Entry condition and examples | Approval and evidence |
|---|---|---|
| **Standard** | A repeatable, reversible, low-risk action within a documented pre-approved procedure; it cannot change decisions about people, data meaning, access, retention or service commitments. An explanatory typo fix may qualify; changing an operating command does not qualify just because it is in Markdown. | The relevant accountable change role approves the exact procedure and its conditions in advance, independently of its requester/implementer. Each execution records the procedure version, checks and result. **No approved standard-change catalogue is claimed yet.** Outside its conditions, reassess as normal. |
| **Normal** | Planned changes that may affect routing, decisions, deadlines, a supplier, model quality, schema/units, privacy or recovery. Both original incidents belong here; so does changing the model used at fallback level 3. | The [RACI](raci.md) selects one accountable role: product owner for release/data-source/retirement; risk and governance lead for retraining. Complete evidence and relevant consultation before independent approval and deployment. Treat model validation and serving release as linked records if they have different accountable roles. |
| **Emergency** | A narrowly scoped action needed to stop or limit current harm, such as rolling back an incompatible prompt or form. This is not a shortcut for an unfinished planned release. | Primary on-call can execute the bounded response under the incident procedure. Record the reason, action, risk and checks as soon as possible; then obtain independent reassessment and approval of the actual change. Incident command's A/R does not authorise self-approval. A retrospective reviewer may require reversal or a normal corrective change. |

The named approver must be independent of **both requesting and implementing** that change. If the usual accountable person is involved, record a qualified authorised substitute and why the separation holds. A role-title switch, an automated test or a generated review does not supply independent human approval. A normal release waits if that separation cannot be established. Emergency necessity and any outstanding retrospective approval remain visible.

## The six verbs and the record they leave

| Verb | Required record | Who supplies it |
|---|---|---|
| Recorded | Purpose; affected inventory IDs; exact old/new versions and input meanings; requester, author and operator; planned window; expected outcomes; downstream consumers; links to incident/ADR/PR. | Model owner for behavioural changes; platform engineer for implementation details. |
| Tested | Compatibility and negative cases, relevant model/group results, rollback test, and the precise tested artifact/configuration. Record failures and tests not run. A schema-valid response is not proof of correct meaning or destination. | Model owner with platform engineer; risk lead specifies material rights/privacy checks. |
| Assessed | Lane rationale; people and deadlines affected; SLO/budget and queue evidence; dependency, privacy, audit and manual-capacity risks; explicit abort conditions. | Accountable change role, consulting the risk lead and affected product/platform roles. |
| Approved | Actual independent reviewer, authority, artifact/version, decision, time, conditions and remaining risks. For emergency work, approval follows implementation and assesses what actually happened. | The single accountable change role or documented independent substitute. |
| Implemented | Execution time and operator; immutable artifact/configuration; scoped action; previous version retained; rollback authority and exact procedure. | Platform engineer, with model owner where needed. |
| Verified | Active version and continued traffic; immediate and delayed outcome checks; affected-work follow-up; decision to keep, roll back or investigate; scheduled review dates. | Platform engineer records operational results; model/product owners assess quality and customer outcomes. |

Before a planned deployment, verification must have an owner and measurable criteria. Reuse the applicable [runbook](../runbooks/README.md), [degradation limits](../degradation.md) and [governance gaps](../governance/gap-analysis.md); do not invent a safe duration from a low burn rate. Rolling-window success, a cleared page and an empty queue answer different questions. Preserve original deadlines and the incident's evidence when replaying or repairing work.

## Record CW-01: triage vocabulary v2

This is a retrospective required-record example grounded in Ali's [10 December rehearsal](../runbooks/triage-v2.md), not a claim that the original change passed a release process. Existing runbook wording remains the observation record.

| Field | Filled record |
|---|---|
| What changes, and why | Adopt the regulator's 2023 category names in the triage prompt/validator. The routing lookup still expects the original names: for example, `Credit card` is accepted but does not match `Credit card or prepaid card`. |
| Expected outcome | The intended vocabulary update must preserve correct team routing, not merely valid JSON/category acceptance. Existing complaints retain their receipt/deadline and can finish. |
| Lane and risk assessment | **Normal** for the planned prompt/vocabulary release: affects destination, backlog and deadlines. **Emergency** for rollback after impact. Retaining level 1 and restoring the compatible prompt is the runbook response; level 2 changes drafts only. |
| Requester / author / operator | Original release requester and author are **not established**. Ali operated the recorded rehearsal. That is not evidence that Ali authored the original teaching change. |
| Tests run / tests required | Source inspection and rehearsal demonstrate that validation can succeed while routing fails. A recorded pre-release compatibility test is **not available**. Required before re-release: enumerate accepted categories against `ROUTING`; test known-team examples for old/new names and malformed outputs; observe delayed sendbacks and rollback behaviour. |
| Approved by | Required role: complaints product owner, with risk/governance consulted on deadlines and impact. Actual independent release/retrospective approval: **pending/not recorded**. Check requester/implementer conflicts before naming the reviewer. |
| Implementation / timeline | Fault enabled **13:07:47 CET**, disabled **13:18:51 CET** on 10 December 2026. Recorded exposure **11m04s**. These are rehearsal observations, not approval of a future exposure length. |
| Fall-back and responsibility | Primary on-call restores the compatible prompt with the runbook's scoped `triage-v2` OFF action; preserve the previous vocabulary/routing contract and follow affected work. Escalate if routing does not recover. Do not silently duplicate complaints or assume every unassigned case goes to the same team. |
| Verified by | Reached-a-team was **74.39%** around 13:15; valid-triage remained **100%**. The fast page was observed firing then; exact onset is unknown. By about 13:25 routing was **100%** and the page absent, with **154** awaiting dispatch. Queue first observed empty about **13:44**; five-minute answered-in-time then **96.17%**, after **82.88%** around 13:37. These are checkpoint readings, not an hour/30-day attainment claim. |
| Outstanding evidence / disposition | Complete incident-wide answer outcomes were not established before record expiry. Keep this limitation; do not convert the one inspected answered complaint into proof for the cohort. **Do not re-release the incompatible vocabulary**; prepare a normal compatibility change with tests and review. |

Through the six verbs: **record** both vocabulary and downstream routing; **test** their shared contract; **assess** normal-change/customer-deadline risk; obtain independent **approval**; **implement** a versioned compatible bundle with rollback; **verify** routing, backlog and eventual answers. For the observed rollback, implementation and immediate verification came before any recorded independent retrospective approval; that approval remains missing evidence.

## Record CW-02: credit form v2

This is a **source-grounded planned record**, not our incident result. The pinned teaching [form schema](https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/lab/form.py) accepts both versions, while [loadgen](https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/lab/loadgen.py) changes duration from months to rounded-up years. The model's training meaning remains months. The [candidate runtime and baseline fallback drill](inventory.md#reconcile-declarations-against-the-credit-audit-trail) are recorded separately. The form-v2 fault drill itself has **not run**.

| Field | Filled record |
|---|---|
| What changes, and why | UI/form `2026.11` asks for loan duration in months; `2026.12` asks in years. The intended UI simplification changes the numerical meaning passed to the existing model unless explicitly adapted. |
| Expected outcome | Equivalent loan duration must produce the same canonical model input and equivalent assessment under an unchanged model. Approval, referral and group behaviour must not change merely because the display unit changed. |
| Lane and risk assessment | **Normal**, linked data-source/form and release records: changes credit decisions about people. Consult risk/governance, model owner and platform engineer; include both GBM and scorecard and the loan-book consumer. Active harm may justify a separate emergency rollback. |
| Requester / author / operator | No real Norvane requester/author is established by the dossier. Future lab operator and exact tested artifact must be recorded before the drill. |
| Tests run / tests required | Source review identifies the unit mismatch; **no own-run release/drill test result yet**. Required tests: explicit version-to-unit contract; 24 months versus 2 years mapping to canonical 24; boundary/fractional cases; refusal or correction of ambiguous values; both model paths; audit version/input capture and rollback. `ceil(months/12)` loses information, so multiplying every old v2 value by 12 is not a proven repair. |
| Approved by | Required role: credit product owner for form/data contract and release, independent of requester/implementer; risk/governance consulted. Any retrained model has a separate risk-lead approval under the retraining row. Actual approvals: **pending**. |
| Implementation / timeline | Planned only. Keep the prior form and unit contract available; record actual switch times and ensure the gateway's accepted version and the model's canonical schema agree. No serving time or count is claimed. |
| Fall-back and responsibility | Primary on-call restores the previous compatible form using the credit runbook/control after the runtime plan is reviewed. Identify queued and decided affected applications by form version and timestamps; preserve original answers and audit history. Ambiguous values need correction/review, not an unlogged mass rescore or silent decision replacement. |
| Verified by | Planned: active form/model versions, accepted/rejected input evidence, continued traffic, approval/referral band, per-version audit counts, and affected-case disposition. Observe the first hour where available, then the cadence below. No alert latency, SLI, default rate or successful rollback is claimed for our credit run. |
| Outstanding evidence / disposition | Form-v2 exposure, unit tests against the implemented adapter, case follow-up and independent review remain open. **Do not release the incompatible form contract**. The teacher's example timings and default figures are not our measurements. |

Through the six verbs: **record** the unit and version change; **test** semantic equivalence; **assess** lending and downstream risk; independently **approve** the tested bundle; **implement** it with a known prior version; **verify** live versions and outcomes by form/model. A green HTTP schema check does not complete the second verb.

## Review cadence after a material change

The following is the **course's proposed operating cadence**, not a claim that these reviews have occurred or that a reminder has been installed. Immediate release monitoring and incident response run before the first calendar checkpoint. One compressed lab day is not automatically one day of production evidence.

| Checkpoint | Question and evidence | Responsible follow-up |
|---|---|---|
| 24 hours | Does it operate as designed? Review versions, SLO/burn/error signals, queues, traces, audit completeness and any rollback. | Platform engineer records; model/product owners examine behaviour. |
| 7 days | Do early outcomes agree? Complaint sendbacks and late answers; credit approval/referral proxies. Do not call a seven-day credit proxy measured eventual default performance. | Model owner with product owner. |
| 30 days | Is the intended outcome being achieved? Use actual window coverage, error budget, group results, complaints and cost; account for missing periods. | Product owner with model and risk roles. |
| Quarterly | Should every inventory item remain, improve, be retrained, replaced or retired? Reconcile what was declared with what actually ran and consider downstream consumers. | Product owner accountable; all four roles contribute to the [dated review](reviews/2026-12-10-quarterly.md). |

Source: [L04 sections 5–7 and change-record template](https://education.tangoai.fr/courses/operating-ai-at-scale/m04-operating-model/04-platform-team-and-review-cadence/), [project deliverables](https://education.tangoai.fr/courses/operating-ai-at-scale/m04-operating-model/04-platform-team-and-review-cadence/project). The six-verb and separation requirements were checked against the official sources above on 10 December 2026. The checkpoint intervals are a course design choice, not statutory review deadlines.
