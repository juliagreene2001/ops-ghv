# Who does the work and who approves it

The group uses the role mapping below for the fictional company. Ali Vakof and Julia Greene are the two active group members (the professor was notified on 11 December 2026 that the third registered member is not participating) and form the authorised review committee. The committee records one eligible approver for each change. An author or implementer can present evidence and must recuse from independent approval of that work. Julia accepts the AI product owner role and can independently review and approve Ali's work for the committee when she has the authority for that decision and took no part in requesting or implementing the change. Retraining remains gated on an independent second-line risk reviewer, and release needs the product owner or an authorised substitute. [Team and contribution record](team.md)

R means responsible for doing the work. A means accountable for the
outcome and sign-off. C means consulted before the relevant decision.
I means informed afterwards. Every row has one A; a row can have more
than one R when the work has distinct parts.

## The five processes

| Process | Product owner — Julia | Model owner — Ali | Platform engineer — Ali | Risk/governance — second-line role (unfilled dedicated seat) | Norvane management body | Norvane internal audit |
|---|---|---|---|---|---|---|
| Release | A | R: model, prompt or configuration change | C: SLO and rollback impact; R when deploying | C: effects on people, deadlines and controls | — | — |
| Incident | I | C: model diagnosis | A/R: on-call response | I; C when a person or deadline is affected | I if major | — |
| Retraining | C: intended purpose and acceptable tradeoffs | R: train and evaluate | C: serving version, rollout and rollback | A | — | — |
| Data-source change | A | R: schema, units, features and evaluation | C: integration and rollback | C: purpose, access and effect on people | — | — |
| Retirement | A | R: quality and dependency analysis | R: technical switch-off and verification | C: duties, records and replacement controls | I | I |

Management body and internal audit are fictional Norvane functions. We
have not assigned a student to impersonate an independent audit or claim
that either function approved our work.

## Separation check for each row

[Regulation (EU) 2024/1774, Article 17(1)(b)](https://eur-lex.europa.eu/eli/reg_del/2024/1774/oj/eng)
requires the change-approval function to be independent of the functions
requesting and implementing the change. Article 17(1)(g) addresses approval
of emergency changes after implementation. We checked the official
EUR-Lex text on 10 December 2026. The one-A-per-row convention comes from
the course; a RACI table alone is not evidence that the legal control works.

- **Release:** Julia approves work requested and implemented by other
  people. Check the actual requester and implementer before approval. If
  Julia requested or implemented this change, record an independent
  authorised substitute; do not treat a role switch as independence.
- **Incident:** Ali can lead and execute response. Incident coordination
  is distinct from approving a change. Each emergency change has a record,
  reason, implementation time, checks, rollback and independent
  retrospective approval by the accountable change role. The emergency
  lane changes approval timing; it does not remove approval.
- **Retraining:** The independent risk reviewer signs the model-quality/governance decision
  after Ali's evaluation. If that reviewer requested or implemented the
  retraining, another independent authorised approver is needed. A good
  overall score does not substitute for the group and use-case checks.
- **Data-source change:** Julia approves the source/form/schema contract
  while Ali implements it and the risk reviewer is consulted about purpose and
  affected people. The same requester/implementer conflict check applies,
  including a form that changes months to years.
- **Retirement:** Julia decides the business consequence, Ali prepares
  the dependency analysis and switches the component off, and the risk reviewer
  checks the remaining duties. Verify an adequate downstream replacement
  before switch-off. If Julia requested or implemented this retirement,
  use an independent authorised substitute for sign-off.

The change record names any substitute and retains exactly one A. It
must explain why that person is independent and has authority; changing
a name in this table is insufficient. If no suitable approver is
available, a normal change is not ready to release. Emergency necessity
and later approval are recorded honestly, including any pending review.

Julia's secondary on-call role does not automatically make her the
approver of her own emergency action. Approval belongs to a different
qualified person. Nor can an automated check or a generated review stand
in for the course's required review by another group member.

## Two cells we considered differently

**Incident accountability stays with the platform engineer.** The person
with the on-call context can act promptly on SLO, queue and deadline
evidence. The alternative is product-owner accountability, which makes
business authority more direct but can delay urgent action while someone
else is contacted. We inform the product owner and escalate business or
deadline risks; emergency changes retain their separate approval trail.

**Retraining accountability stays with risk and governance.** A new
credit model can change who is refused or referred, even when availability
and pooled accuracy look acceptable. The alternative is product-owner A
with risk/governance C; that keeps a simpler product chain but provides
less direct control over that tradeoff. We chose the course's stronger
independent sign-off structure; the exclusion policy and measured model results are recorded in [ADR 0003](../adr/0003-sensitive-attributes.md).

These are the two active members' confirmed governance design choices as of
11 December 2026, not a claim that a specific credit retraining has already
received independent second-line approval. Actual release and retraining
approvals remain separately evidenced in the [change workflow](change-workflow.md).

## Source

The process set, incident exception and two accountability alternatives
follow [L04, sections 4–5](https://education.tangoai.fr/courses/operating-ai-at-scale/m04-operating-model/04-platform-team-and-review-cadence/).
The [L04 project instructions](https://education.tangoai.fr/courses/operating-ai-at-scale/m04-operating-model/04-platform-team-and-review-cadence/project)
require one A per row, a separation check for every row and explanation
of two disputed cells.
