# L03 baseline evidence — 2026-12-10

Measured from clean teaching commit `400414178990b847684656d30f862d2da3fcb8af` in a separate lab checkout. A fresh no-cache build trained both baseline models; isolated one-off containers ran each card. No application stack, traffic, sensitive-feature variant or policy selection is claimed.

- `gbm-card.txt`: complete unchanged required GBM stdout; also pasted into the model card appendix.
- `scorecard-card.txt`: complete unchanged level-3 fallback stdout, retained separately for the later portfolio review.
- `baseline-comparison.json`: parsed printed values, including group populations; null AUC preserves unavailable estimates.
- `provenance.json`: command times, source/image/data/model/file hashes, versions and measurement limits.
- `model-artifacts.json`: model metadata and hashes only; no model binaries.
- `installed-packages.txt`: actual built-image package versions.
- `build.log`: fresh dependency installation and executed training evidence.
- `uci-source-check-2026-12-10.md`: metadata check for UCI record 573 / DOI C5QG88; not a new byte-for-byte data download.

The raw dataset and fitted model binaries remain outside the group repository. The OOF metrics and loaded-model all-row decisions have different evaluation meanings; see the model card. The selected roles are recorded in the governance documents. The later project policy is accepted in [ADR 0003](../../../adr/0003-sensitive-attributes.md), with candidate measurements and runtime checks recorded separately; this historical baseline evidence is unchanged. Member acceptance, independent review and serving promotion remain open.
