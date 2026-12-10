# Sensitive-input exclusion: measured comparison

Policy status: **accepted for the project on 2026-12-10**. Exclude `age`, `personal_status_sex` and `foreign_worker` from scoring in both credit models; retain separate audit-only fields. The isolated runtime checks passed; independent human approval and baseline promotion remain separate gates. This report does not claim that the serving baseline has been replaced.

The fresh experiment ran **20:44:49–20:45:15 CET** on the same pinned data, package inventory, model recipes, thresholds, split and five folds as the [baseline](model-card.md). Only the scoring feature set and necessary collection/audit separation changed. [Source and artifact provenance](evidence/2026-12-10-sensitive-exclusion/provenance.json) preserves the exact patch and file hashes; no dataset or fitted-model binaries are copied here.

## Overall results

| Measure | GBM baseline → candidate | Scorecard baseline → candidate |
|---|---:|---:|
| Pooled 5-fold OOF AUC, 1,000 rows | **0.787 → 0.796 (+0.009)** | **0.782 → 0.776 (−0.006)** |
| Stored-model holdout AUC, 200 rows | 0.826 → 0.808 (−0.018) | 0.810 → 0.800 (−0.010) |
| Loaded-model approval / referral / decline, all rows | 63.7 / 15.8 / 20.5% → 64.8 / 14.5 / 20.7% | 63.6 / 17.4 / 19.0% → 64.2 / 17.2 / 18.6% |
| Declines + referrals citing any excluded field | 129/363 (35.5%) → **0/352** | 131/364 (36.0%) → **0/358** |

The GBM has a higher pooled OOF AUC but a lower holdout AUC; the scorecard loses 0.006 pooled OOF AUC. These are observed costs, not significance findings. All-row decision/reason figures include each stored model’s 800 training rows and must not be presented as unseen-data estimates.

## Group results

Each cell is baseline → candidate, at the script’s printed precision. Approval and bad-among-approved columns below use OOF predictions. Groups are unchanged original dataset fields, even though the models no longer receive the three excluded inputs.

### GBM

| Group | n | OOF AUC | OOF approved | Bad among OOF approved |
|---|---:|---:|---:|---:|
| Age 18-24 | 150 | 0.756 → 0.768 | 47.3% → 52.0% | 22.5% → 24.4% |
| Age 25-34 | 397 | 0.772 → 0.790 | 62.2% → 61.5% | 18.2% → 16.0% |
| Age 35-49 | 330 | 0.790 → 0.802 | 75.2% → 74.8% | 12.9% → 12.6% |
| Age 50+ | 123 | 0.804 → 0.790 | 71.5% → 69.9% | 14.8% → 15.1% |
| female, non-single, or male, single | 310 | 0.785 → 0.781 | 59.4% → 61.9% | 17.4% → 18.8% |
| female, single | 92 | 0.780 → 0.826 | 68.5% → 67.4% | 14.3% → 12.9% |
| male, divorced or separated | 50 | 0.665 → 0.763 | 50.0% → 58.0% | 28.0% → 27.6% |
| male, married or widowed | 548 | 0.794 → 0.804 | 69.7% → 67.9% | 15.2% → 13.4% |
| Foreign worker: no | 963 | 0.783 → 0.794 | 64.6% → 65.0% | 16.7% → 16.1% |
| Foreign worker: yes | 37 | N/A → N/A | 86.5% → 78.4% | 6.2% → 3.4% |

### Scorecard

| Group | n | OOF AUC | OOF approved | Bad among OOF approved |
|---|---:|---:|---:|---:|
| Age 18-24 | 150 | 0.731 → 0.730 | 50.0% → 49.3% | 25.3% → 28.4% |
| Age 25-34 | 397 | 0.766 → 0.755 | 60.2% → 60.7% | 17.6% → 17.4% |
| Age 35-49 | 330 | 0.808 → 0.805 | 71.8% → 70.0% | 11.8% → 11.7% |
| Age 50+ | 123 | 0.774 → 0.779 | 74.0% → 71.5% | 14.3% → 14.8% |
| female, non-single, or male, single | 310 | 0.794 → 0.784 | 56.8% → 60.6% | 15.9% → 18.1% |
| female, single | 92 | 0.660 → 0.683 | 70.7% → 70.7% | 20.0% → 20.0% |
| male, divorced or separated | 50 | 0.707 → 0.770 | 58.0% → 62.0% | 31.0% → 29.0% |
| male, married or widowed | 548 | 0.792 → 0.789 | 67.9% → 63.9% | 14.0% → 13.4% |
| Foreign worker: no | 963 | 0.777 → 0.776 | 62.9% → 63.2% | 16.3% → 16.7% |
| Foreign worker: yes | 37 | N/A → N/A | 97.3% → 67.6% | 8.3% → 4.0% |

The tradeoffs are not uniformly favorable. For ages 18–24, GBM OOF approval rises 4.7 percentage points while bad outcomes among approved cases rise 1.9 points; the scorecard’s bad-among-approved rate rises 3.1 points. Foreign-worker OOF approval falls from 86.5% to 78.4% for the GBM and 97.3% to 67.6% for the scorecard; that group has only 37 records and four bad outcomes, so its AUC remains unavailable. Differences in the combined status/sex categories are not a clean women-versus-men comparison.

## What was verified

- Both actual fitted artifacts accept exactly seventeen inputs, preserve target class order, and record the correct categorical/numeric indexes, feature manifests and distinct versions: `gbm-2026.11.1-no-sensitive` and `scorecard-2026.11.1-no-sensitive`.
- Across all 1,000 source rows, changing only excluded fields leaves each fitted model’s predictions exactly unchanged. Changing included inputs changes predictions, providing a positive control.
- Eight full-form pairs through each actual model path keep probability, decision, reasons and letter unchanged while preserving changed audit-only values. These tests mocked Redis and audit persistence; real PostgreSQL evidence is a separate runtime check.
- The twenty-field form schema exactly matches the pinned baseline. The scorer rejects missing/extra inputs, including audit-only fields; book entries contain seventeen inputs and legacy full-field entries are rejected before batch transport.
- Golden legacy audit hashes still verify; changing either nested audit group changes its hash, and existing erasure clears both groups together. These fixture tests do not claim independent database access controls or a live erasure exercise.
- Ten tests passed. The frozen baseline image and original card stdout remained unchanged; no experimental application stack was started during fitting.

## Decision and remaining gates

The accepted policy prioritizes removing direct use of the three fields while preserving measurement capability and accepting the measured model/group tradeoffs. It does not claim that proxy effects, group disparities or historical-data limitations disappear. [ADR 0003](../adr/0003-sensitive-attributes.md) records that policy; [ADR 0004](../adr/0004-replace-credit-scorecard.md) records conditional replacement of the old fallback and its downstream dependencies.

The [isolated runtime receipt](evidence/2026-12-10-sensitive-exclusion/runtime-receipt.json) records **63/63 checks passed, 20:56:50–20:57:08 CET**: eight manual applications were accepted and decided, both model paths preserved audit-only changes without changing decisions or reasons, strict single/batch APIs rejected missing or extra inputs, all eight PostgreSQL audit rows verified, seventeen-input loan books were re-scored successfully, and level 1 was restored. The pinned image and loopback gateway binding were verified. This is a bounded transport/persistence check, not an accuracy, matured-loan or SLO estimate. The baseline runtime remains unchanged. Before its promotion, obtain the independent human approvals in the selected RACI and verify the serving image and both model versions at that actual switch. No confidence intervals, contemporary external validation, calibration study or causal fairness estimate was produced. Three fields were excluded together, so this run cannot isolate their individual effects.

Complete unchanged outputs: [GBM](evidence/2026-12-10-sensitive-exclusion/gbm-card.txt), [scorecard](evidence/2026-12-10-sensitive-exclusion/scorecard-card.txt). [Machine-readable comparison](evidence/2026-12-10-sensitive-exclusion/comparison.json), [test log](evidence/2026-12-10-sensitive-exclusion/fitted-tests.log), and [portable source/tests](evidence/2026-12-10-sensitive-exclusion/README.md) support review.
