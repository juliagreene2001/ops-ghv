# Baseline credit fallback drill — 10 December 2026

After a verified twenty-minute warm-up, the single baseline level-3 drill
completed and restored level 1 with all faults off. Level 3 was requested
at **21:08:47.770938 CET**, acknowledged at **21:08:48.051417**, and restoration
was acknowledged at **21:09:48.073460**. Controls were independently read back
at **21:09:48.335959**. The requested interval was 60.001068 seconds; the
acknowledgement interval was 60.022043 seconds. Neither is exact first/last
model use, because controls are cached independently.

The [reviewed receipt](receipt.json) links the pinned source/image, healthy
warm-up, sampled guards, independent watchdog cleanup, counter changes and
actual audit checks. Both the normal monitor and watchdog restored level 1.
There was no early abort. The queue's sampled peak was zero; sampled audit
and pipeline error counters stayed zero. The audit chain verified with
2,598 decisions and zero erased, and the GBM scoring counter rose by eleven between the post-rollback
observations. This does not prove all submitted work or
future loan outcomes completed.

## Dated own-run inventory

The exact [query](inventory.sql), [before](inventory-before.txt) and
[after](inventory-after.txt) outputs are retained, together with command
timestamps in their matching JSON files. The after query ran at
**21:09:54.431342 CET**. It counted 2,485 GBM rows and **113 scorecard rows**.
The scorecard's audit shares were 0.593 approve, 0.407 refer and 0 decline.
A separate exact count verified **67 approvals and 46 referrals**; **16 of
the 46 referrals cited Personal status and sex**. The raw scorer counters
had 67 approvals, 22 referrals and 24 declines: level 3's inherited level-2
rule converted those declines to referrals before audit/release.

All retained scorecard records in this baseline came from this drill:
there were none in the preflight SQL. The first and last scorecard audit
records were **21:08:50.075348** and **21:09:46.364191 CET**. The unfiltered
GBM count spans the preceding baseline history. Audit rows are not a
receipt-time cohort, and a short drill is not a quality or SLO estimate.

This used the original twenty-input baseline models. It is separate from
the eight-case exclusion-candidate check, does not promote that candidate,
and does not establish member attendance or independent human approval.
The external evidence keeps raw samples and the reviewed bounded runner;
the receipt preserves their hashes. No applicant features, letters,
dataset or fitted model binaries are included here.
