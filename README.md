# Norvane Finance's complaint platform: group repo

This repository is your group's copy of **Norvane Finance's complaint
platform**, the running case of the *Operating AI Systems at Scale* course.
Norvane Finance is a fictional European consumer-finance company; the
complaints its platform handles are real, written by consumers to the US
Consumer Financial Protection Bureau (CFPB) and published in the public
domain.

The platform runs on your laptop with Docker: a large language model (LLM)
reads each complaint and routes it to a team, people answer it, and a
15-business-day clock runs. Your group **operates** it: you set its service
level objectives (SLOs), write what to do when they burn, watch it from the
inside, document it for a regulator, and organise the team that runs it. At
the end you defend those choices, as the team that would be woken at three in
the morning.

## Team

| Name | GitHub | Role |
|---|---|---|
| Julia Greene | [juliagreene2001](https://github.com/juliagreene2001) | AI product owner; normal-release, data-change and retirement approval; secondary on-call; independent review on Ali-authored changes |
| Ali Vakof | [avakof](https://github.com/avakof) | Model owner; AI platform and reliability engineer; primary on-call |
| Marouane Housni | [Marone1hooss](https://github.com/Marone1hooss) | Not participating (professor notified 11 December 2026); originally proposed for risk and governance |

Ali Vakof and Julia Greene are the two active members delivering this repository and slide deck, and form the authorised project review committee. See the [contributions and role assignments](docs/operating-model/team.md) and [approval responsibilities](docs/operating-model/raci.md).

## How this repo grows

| Lesson | What your group adds | Where |
|---|---|---|
| L01 · SRE for AI | Service level objectives and their error budgets, three runbooks, the degradation hierarchy, the on-call charter, a first decision record | `docs/slos.md`, `slo/slos.py`, `docs/runbooks/`, `docs/degradation.md`, `docs/on-call-charter.md`, `docs/adr/` |
| L02 · Observability at scale | The platform instrumented end to end, the observability dashboard, a blameless post-mortem, one chaos experiment | the lab, `docs/` |
| L03 · Governance and the EU AI Act | A model card and data sheet, the AI Act classification and its gap analysis, for Norvane Finance's credit model | `docs/` |
| L04 · The AI platform team | The team structure and its RACI (who is Responsible, Accountable, Consulted, Informed), the operational maturity assessment | `docs/` |
| L05 · Review | Project clinic: what the defence will ask | |
| L06 · Project defences | What your group defends | |

Starter files for later lessons arrive as **pull requests** opened by the
teaching team. Review and merge them like any other change.

## Project documents

Start with the [completion checklist](docs/project-completion.md). It
separates recorded technical work from unfinished runtime checks and actual
group reviews; a linked document is not a claim that every gate is closed.

| Area | Documents and evidence |
|---|---|
| Reliability | [SLOs and measured budgets](docs/slos.md), [SLO definitions](slo/slos.py), [runbook choices](docs/runbooks/README.md), [triage-v2](docs/runbooks/triage-v2.md), [provider failure](docs/runbooks/llm-overloaded.md), [dispatch capacity](docs/runbooks/dispatch-short.md), [report failure](docs/runbooks/report-fails.md), [degradation levels](docs/degradation.md), [fallback checks](docs/fallback-checks.md), [on-call charter](docs/on-call-charter.md) |
| Observability | [Dashboard guide](docs/dashboard.md), [dashboard JSON](grafana/dashboards/observability.json), [L02 exercise and follow-up](docs/exercises/2026-12-10-l02-ex1.md), [report-failure post-mortem](docs/postmortems/2026-12-10-report-fails.md), [chaos experiment](docs/chaos/001-dispatch-short.md), [retention policy and activation](docs/retention.md) |
| Governance | [Model card](docs/governance/model-card.md), [datasheet](docs/governance/datasheet.md), [classification](docs/governance/classification.md), [gap analysis](docs/governance/gap-analysis.md), [baseline evidence](docs/governance/evidence/2026-12-10-l03-baseline/README.md), [sensitive-input comparison](docs/governance/sensitive-exclusion-comparison.md), [candidate provenance and tests](docs/governance/evidence/2026-12-10-sensitive-exclusion/README.md) |
| Operating model | [Inventory](docs/operating-model/inventory.md), [team](docs/operating-model/team.md), [RACI](docs/operating-model/raci.md), [change workflow](docs/operating-model/change-workflow.md), [portfolio review](docs/operating-model/reviews/2026-12-10-quarterly.md), [maturity assessment](docs/operating-model/maturity.md) |
| Decision records | [0001: SLO objectives](docs/adr/0001-slo-objectives.md), [0002: telemetry](docs/adr/0002-telemetry.md), [0003: sensitive attributes](docs/adr/0003-sensitive-attributes.md), [0004: credit-scorecard replacement](docs/adr/0004-replace-credit-scorecard.md) |
| Defence | [Ten-minute presentation PDF](docs/defence/defence.pdf), [presentation guide and evidence](docs/defence/README.md) |

## How we work

- **Every change goes through a pull request,** reviewed by another member
  before it reaches `main`.
- **One decision, one record** in `docs/adr/`: an objective, an alert, a
  degradation rule, a rota. Every member writes at least one. At the oral
  defence, each of you defends one of the group's choices, unprepared.
- **The commit history is graded.** Commit in small steps, with messages that
  say why.
- **A runbook nobody has rehearsed is a guess.** Every runbook says when it
  was last run on the lab, with which switch, and what the dashboard showed.
- **Every figure says where it came from:** the date, the lab's switches and
  level, and how long you measured.

## Start the lab

For a fresh lab, start Docker Desktop, then in a terminal in this folder:

```bash
docker compose up -d --build
python3 scripts/phoenix_retention.py --endpoint http://127.0.0.1:6006
```

The second command previews Phoenix's one-day, hourly cleanup policy.
Apply the returned plan with the command in [retention.md](docs/retention.md#preview-and-apply-the-phoenix-policy),
using the same endpoint, then verify its readback. The environment variable
alone does not select the hourly schedule. If you already have an ephemeral
L02 installation, follow that document's migration procedure before adopting
the new storage volumes. Fresh volume declarations do not copy old data.

Grafana's dashboard is at http://localhost:3000, Prometheus's alerts at
http://localhost:9090/alerts and Phoenix is at http://localhost:6006.
Published ports default to loopback; keep the address when overriding them
as shown in [.env.example](.env.example). Everything else (changing a port, the fault
switches, the degradation levels, regenerating the SLOs, the optional real
model) is in [`LAB.md`](LAB.md).

## Layout

```
compose.yaml, Dockerfile   the L02 lab: thirteen containers
lab/                       the platform's services and the simulated world
slo/slos.py                your SLOs: the one file to edit (slo/build.py writes the rest)
prometheus/, grafana/      generated rules and dashboard, and their settings
data/                      the 8,000 complaints and where they come from
docs/
  slos.md                  your objectives and error budgets, in words
  runbooks/                one runbook per failure, and why these three
  degradation.md           the four levels, and what each loses
  on-call-charter.md       who is woken, for what, and what happens after
  adr/                     decisions about objectives, telemetry, scoring and retirement
  dashboard.md, retention.md  L02 dashboard queries and trace/log retention checks
  exercises/, chaos/       L02 mystery diagnosis, experiment plans and measured outcomes
  postmortems/             L02 report failure, recovery timeline and follow-up
  governance/              L03 classification, gap analysis, model cards and credit evidence
  operating-model/         L04 inventory, responsibilities, change records and portfolio review
  defence/                 L05 slides, speaker notes and reproducible PDF build
  project-completion.md    hand-in checklist and items still awaiting the group
LAB.md                     how to run, break and degrade the lab
```

## Keys

The lab needs no key: its LLM is a stand-in that costs nothing. If you point
it at a real model (`LAB.md`), the key goes in a `.env` file, which
`.gitignore` already excludes; copy `.env.example` to start one. **If a key
reaches GitHub, even for a minute, tell the teaching team at once** so it can
be revoked. Deleting the commit does not help: the key has already been
copied.

## Data

The complaints are from the CFPB's Consumer Complaint Database, in the public
domain; `data/README.md` says which export, how the sample was drawn, and what
was removed. Some letters still name real companies: never quote one in your
documents.

## Ownership

**No licence is granted for this repository.**
- **The template:** this README, the lab, the `docs/` templates and the folder
  structure remain the course author's intellectual property. Do not reuse
  them outside the course.
- **Your work:** what your group writes here belongs to your group.
