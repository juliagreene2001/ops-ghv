# Runbook: Triage vocabulary incompatible with routing

## Detection

*Which alert fires, on which SLO, after how long: measured on our lab.*

## First check

*What was released or changed, and where to look.*

## Rollback

*The exact command, and how to verify that it worked.*

## The work done wrong in between

*What happens to the complaints already misrouted, unassigned or failed, and
who handles them.*

## Re-evaluation or retraining trigger

*When the answer is new data or a new vocabulary rather than old code.*

## Degradation

*Which level to move to, who decides, and for how long at most.*

## Last rehearsed

Date: 2026-12-10, Europe/Paris (CET).
Fault switch: triage-v2.
Degradation level: 1 throughout the rehearsal.
Other fault switches remained OFF.

Observations were recorded from Prometheus and Grafana screenshots.
Times without seconds are approximate observation times.

| Time (CET) | Observation |
|---|---|
| 13:07:47 | Enabled triage-v2. |
| Around 13:15 | Reached-a-team measured 74.39% over five minutes. Valid-triage remained 100%. SLOBurn14_4x for reached-a-team was observed firing. Exact first firing time was not recorded. |
| 13:18:51 | Disabled triage-v2. The CLI confirmed all faults OFF and degradation level 1. Actual fault duration: 11 minutes 4 seconds. |
| Around 13:25 | Reached-a-team recovered to 100%; the fast-page query returned no firing series. Dispatch queue: 154. Answered-in-time: 98.95%. |
| Around 13:37 | Reached-a-team remained 100% and the fast page remained cleared. Dispatch queue: 31. Answered-in-time fell to 82.88%, showing delayed deadline impact. |
| Around 13:44 | Dispatch queue first observed empty. Triaged-in-time: 99.81%; valid-triage: 100%; reached-a-team: 100%; answered-in-time: 96.17%. The fast-page query remained empty. |

All success percentages above use the five-minute window.
The lowest observed answered-in-time reading was 82.88%;
the minimum across the entire incident was not established.

Rollback restored new routing before the dispatch backlog cleared.
Customer deadline impact remained visible after the routing alert cleared.
An empty dispatch queue does not prove that every affected complaint
has been answered, and later processing cannot undo a missed deadline.
These observations do not establish attainment of the full 30-day SLO.