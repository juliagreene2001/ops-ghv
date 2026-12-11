# Norvane's AI team

Ali Vakof is the author of the project’s portfolio decisions. Ali Vakof and Julia Greene are the authorised project review committee as of 11 December 2026. Julia owns product review and Ali owns implementation and evidence. A committee member steps aside from independent approval of a change they requested or implemented. The change record names the eligible reviewer and records their actual decision. The risk/governance function remains necessary for credit retraining.

## Contributions and the 11 December rehearsal

Julia authored [PR #1](https://github.com/juliagreene2001/ops-ghv/pull/1), including the first baseline, degradation measurements, incident runbooks, on-call charter and SLO decision. She reviewed the recovery changes in [PR #2](https://github.com/juliagreene2001/ops-ghv/pull/2), approved the separate [L02 import](https://github.com/juliagreene2001/ops-ghv/pull/3), and reviewed the evidence in [PR #4](https://github.com/juliagreene2001/ops-ghv/pull/4).

Ali measured the second baseline, followed failed complaints through recovery, and integrated the L01 changes. His later work covers the tracing stack, dashboard, experiments, report post-mortem, credit comparisons and audit checks, operating model and defence build. Marouane has no recorded project commit or ADR in these PRs. The risk role below was proposed, and independent retraining approval is still open.

Julia requested commits from each member across Steps 1–5 through reviewed PRs and at least one decision record (ADR) authored by each member. For the later steps she suggested that she contribute to observability, the operating model and defence preparation, and that Marouane contribute to credit governance and the defence slides. These suggestions remain open for the members to take up. [Julia’s PR review](https://github.com/juliagreene2001/ops-ghv/pull/4#pullrequestreview-6296652290)

Ali and Julia will present the defence. They plan to hold the portfolio review and timed rehearsal on **11 December 2026 at 15:00 CET**, with a maximum of **15 minutes for the defence including questions**. Julia will cover the reliability work and review questions. Ali will cover the measured incidents, tracing, credit comparisons and implementation. They will record attendance, follow-up actions and elapsed rehearsal time. The ten portfolio decisions are already recorded.

## The four roles

| Norvane role | What this role owns | Line of defence | Student playing the role |
|---|---|---|---|
| AI product owner | The system's purpose, what it may decide, customer outcomes, and the business decision to release or retire it | First | Julia Greene |
| Model owner | Quality throughout the model's life: cards, evaluations, prompts, features, rules, templates, retraining and fallback quality | First | Ali Vakof |
| AI platform and reliability engineer | The shared platform, SLOs, on-call, dashboards, traces, deployment and recovery | First-line support | Ali Vakof |
| AI risk and governance lead | Classification, independent governance challenge, oversight requirements and retraining approval | Second | Marouane Housni (proposed, participation unconfirmed) |

Our real group members are listed in the [README](../../README.md).
One student covers two first-line technical roles because we are three
people representing four functions. That does not make those functions
independent. Norvane's management body remains responsible for the firm's
direction and ICT risk; internal audit is a separate third-line function.
We do not claim that our three-person exercise provides a real bank's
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

Ali is the primary on-call and Julia is the secondary selected by Ali.
We still need the secondary's actual acknowledgement and availability
for each attended exercise. Naming a secondary does not prove that the
secondary attended, answered a page or reviewed a change.

The [RACI](raci.md) assigns normal release accountability to Julia and
retraining accountability to the independent risk role. Ali performs the
technical work. Marouane was proposed for the risk role. For
each change, check the people who requested, authored and implemented it.
Julia cannot independently approve a change she implemented as secondary;
Marouane cannot approve his own requested or implemented retraining. A
different title does not remove that conflict.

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

The mapping is selected; member acceptance, independent peer reviews and
stage contributions require their own dated evidence. No L03 performance,
audit or drill outcome is established by this document.
