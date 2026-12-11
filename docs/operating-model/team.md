# Norvane's AI team

Ali Vakof and Julia Greene are the two active group members delivering this repository and slide deck, and form the authorised project review committee as of 11 December 2026. On **11 December 2026**, the group notified the professor that the third registered member, Marouane Housni, is not participating. Julia Greene confirms and accepts her assigned roles as **AI product owner** and **secondary on-call**, and acts as independent reviewer for work Ali authored or implemented when she took no part in requesting or implementing it. Ali Vakof accepts and holds the **model owner**, **AI platform and reliability engineer**, and **primary on-call** roles. A committee member steps aside from independent approval of any change they requested or implemented; formal credit retraining sign-off remains gated on an independent second-line risk reviewer.

## Contributions and two-person team arrangement

Julia authored [PR #1](https://github.com/juliagreene2001/ops-ghv/pull/1), including the first baseline, degradation measurements, incident runbooks, on-call charter and SLO decision (`ADR 0001`). She reviewed the recovery changes in [PR #2](https://github.com/juliagreene2001/ops-ghv/pull/2), approved the separate [L02 import](https://github.com/juliagreene2001/ops-ghv/pull/3), reviewed the Step 2–4 evidence in [PR #4](https://github.com/juliagreene2001/ops-ghv/pull/4), and completed the 11 December portfolio review sign-off, maturity assessment finalisation and Step 5 submission checks.

Ali measured the second baseline, followed failed complaints through recovery, and integrated the L01 changes. His later work covers the tracing stack, dashboard, experiments, report post-mortem, credit comparisons and audit checks, operating model drafts (`ADRs 0002–0004`) and defence build infrastructure.

Marouane Housni has no commits or ADRs in this repository; the professor was notified on **11 December 2026** that he is not participating. The group is submitting the repository and final slide deck as a two-person team (Ali Vakof and Julia Greene), with no live rehearsal required for this submission.

## The four roles

| Norvane role | What this role owns | Line of defence | Student playing the role |
|---|---|---|---|
| AI product owner | The system's purpose, what it may decide, customer outcomes, and the business decision to release or retire it | First | Julia Greene (accepted 11 December 2026) |
| Model owner | Quality throughout the model's life: cards, evaluations, prompts, features, rules, templates, retraining and fallback quality | First | Ali Vakof (accepted) |
| AI platform and reliability engineer | The shared platform, SLOs, on-call, dashboards, traces, deployment and recovery | First-line support | Ali Vakof (accepted) |
| AI risk and governance lead | Classification, independent governance challenge, oversight requirements and retraining approval | Second | Dedicated seat unfilled (Marouane Housni not participating; professor notified 11 December 2026). Julia Greene provides independent review/challenge on Ali-authored changes where she did not request or implement; formal second-line retraining approval remains gated. |

Our real group members are listed in the [README](../../README.md).
Two active students map onto four Norvane functions because our active
group has two members. That does not make shared functions
independent. Norvane's management body remains responsible for the firm's
direction and ICT risk; internal audit is a separate third-line function.
We do not claim that our two-person exercise provides a real bank's
complete governance or internal-audit organisation.

The product-owner role represents the complaints, credit and digital
channels product responsibilities in this exercise. Each inventory row
still names its specific accountable product or model-owner function,
including the fraud and collections dependencies. A shared student role
must not turn ownership into the vague label “the team”.

## How the platform works with the products

The platform is offered **as a service** to the complaints and credit
teams: reusable deployment procedures, monitoring, trace/log access,
audit interfaces and recovery controls. Product owners decide what the
systems are for; model owners remain responsible for model quality.
Running the containers does not make the platform engineer the owner of
every model decision.

We use **collaboration** for a bounded change that needs joint work, such
as a new form contract, model, fallback or incident investigation. The
change record states the participants and expected result. When the
work is stable and documented, routine use returns to the service
interface. The platform should not become a queue of tickets that blocks
every product change.

## On-call and approval are different responsibilities

Ali Vakof is the primary on-call and Julia Greene is the accepted secondary
on-call (confirmed 11 December 2026). Naming a secondary still does not
retroactively prove that the secondary attended earlier single-operator
drills; each attended exercise records who actually watched the lab.

The [RACI](raci.md) assigns normal release, data-source-change and
retirement accountability to Julia (AI product owner) and retraining
accountability to the second-line AI risk and governance lead. Ali performs
the technical work. Because Marouane Housni is not participating (professor
notified 11 December 2026), the dedicated second-line seat is unfilled in
this two-person team: Julia provides independent governance challenge on
work Ali authored or implemented, while formal second-line retraining
sign-off remains gated on an independent risk reviewer. For each change,
check the people who requested, authored and implemented it. Julia cannot
independently approve a change she requested or implemented, and Ali cannot
approve his own technical work by changing role title.

When the usual approver is involved in implementation or request, the
change record must identify an independent substitute with the relevant
authority and exactly one accountable role. If none is available, a normal
release waits. Emergency action follows the incident procedure and is
independently reviewed after implementation. We do not invent an approval
to complete the paperwork.

## Gaps this arrangement closes

1. **The scorecard has no owner in the course's starting situation.** We
   assign its ongoing quality and validation to the credit model-owner
   role, alongside the primary GBM. It needs its own card and review;
   using it only during an outage does not remove that responsibility.
2. **The person changing a model, prompt or form could also approve it.**
   We separate implementation from approval and check actual involvement
   in every change record. Incident response still has a fast path, with
   a traceable independent review afterwards.

The orphaned fraud model and its collections consumer remain explicit
inventory findings until an owner and supported portfolio decision are
recorded. This team document alone does not close those findings.

## Evidence and limits

The four-role structure, three lines of defence and interaction modes
follow [L04, sections 3–4](https://education.tangoai.fr/courses/operating-ai-at-scale/m04-operating-model/04-platform-team-and-review-cadence/).
The [project instructions](https://education.tangoai.fr/courses/operating-ai-at-scale/m04-operating-model/04-platform-team-and-review-cadence/project)
require the role mapping and two ownership gaps to be explained.

The role mapping is confirmed by both active group members (Ali Vakof and
Julia Greene) as of 11 December 2026, following notification to the
professor that Marouane Housni is not participating. Independent credit
retraining approval remains gated until a qualified second-line risk
reviewer signs off. No L03 performance, audit or drill outcome is
established by this document.
