# Project defence

The [ten-slide PDF](defence.pdf) is the final submission deck presented by Ali Vakof and Julia Greene, the repository's two active group members. Both completed and shared the first quarterly portfolio review on 11 December 2026: nine improvement decisions and one conditional scorecard replacement, recorded in [the review](../operating-model/reviews/2026-12-10-quarterly.md) and [ADR 0004](../adr/0004-replace-credit-scorecard.md). The [speaker notes](speaker-notes.md) allocate 8 minutes 20 seconds to content and 40 seconds to handovers, leaving one minute in the 10-minute presentation slot. Questions have a further 5 minutes, for a 15-minute defence maximum.

## Dated screenshots

All four captures were made on 11 December. The Grafana views show historical data from 10 December. The two terminal images display excerpts of actual command output from the preserved baseline containers in a terminal emulator.

| Slide | Capture | Source and observation |
|---|---|---|
| 4 | [Routing burn](screenshots/routing-burn.png) | Grafana SLO dashboard, panel 10, 10 December 13:04–13:45 CET. The runbook gives the timed queue and deadline observations. |
| 5 | [Complaint trace](screenshots/complaint-trace.png) | Grafana Explore, Tempo trace `397dcdc3805f4719c3f86681ffa739dd`. The eleven spans follow one complaint to its answer on 10 December. |
| 6 | [Baseline scorecard](screenshots/scorecard.png) | Rerun of `python -m lab.card --model scorecard` in the baseline scorer. The slide compares those results with the separately measured candidate. |
| 8 | [Credit audit query](screenshots/scorecard-inventory.png) | A PostgreSQL read counted original scorecard decisions recorded from 20:08:50 UTC inclusive to 20:09:47 UTC exclusive on 10 December. Of 113 rows, 46 were referrals and 16 of those cited status/sex. |

The [trace guide](live-demo.md) is available for preparation. The course calls for the saved PDF during the presentation. [Presentation instructions](https://education.tangoai.fr/courses/operating-ai-at-scale/m05-review-and-defence/06-project-defence/presenting)

## Rebuild locally

Run the following commands at the repository root. The [builder](build_deck.py) uses the fonts bundled with ReportLab, [pinned packages](requirements.txt) and local evidence files. Python 3.12 was used for this build.

```sh
python3 -m venv /tmp/ops-ghv-defence-venv
/tmp/ops-ghv-defence-venv/bin/python -m pip install -r docs/defence/requirements.txt
/tmp/ops-ghv-defence-venv/bin/python docs/defence/build_deck.py
```

The [build manifest](build-manifest.json) records the PDF hash, trace ID and input hashes, including all four screenshots. To render all slides and check the page geometry, embedded screenshots and searchable text, run the following command.

```sh
/tmp/ops-ghv-defence-venv/bin/python docs/defence/render_check.py /tmp/ops-ghv-defence-review
```

The check writes a PNG for each slide and a JSON report to the chosen directory. Review the rendered pages when updating the evidence or speaker notes. The [completion checklist](../project-completion.md) tracks rehearsal attendance, individual contributions and independent approvals.
