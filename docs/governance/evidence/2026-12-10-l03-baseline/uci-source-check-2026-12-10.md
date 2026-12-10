# Dataset source check

Checked the [official UCI South German Credit record](https://archive.ics.uci.edu/dataset/573/south%2Bgerman%2Bcredit)
on 2026-12-10 against the teaching lab's `data/README.md`.

The record confirms 1,000 historical credits from 1973–1975, with 700
good and 300 bad outcomes. Bad credits were deliberately oversampled.
It describes twenty predictors plus the outcome, although the page's
headline feature count is 21. It reports no missing values. Amounts are
transformed DM values; the transformation and original amounts are unknown.
The combined sex/marital-status code cannot reliably reconstruct sex.
The corrected release addresses coding problems in the older Statlog
version. UCI lists donation on 19 June 2020 and the CC BY 4.0 licence.

Citation: South German Credit [Dataset]. (2020). UCI Machine Learning
Repository. https://doi.org/10.24432/C5QG88.

Do not treat the sample's 30% bad-outcome share as a current bank's risk
prevalence, or the combined status field as a clean gender label. The
record does not establish a current lending population, contemporary
collection consent, or a maintenance commitment. Leave undocumented
provenance questions explicit in the datasheet.

Lab-specific changes need separate source attribution: `lab/data.py`
varies amounts and renders applications; the lab relabels DM as EUR
without conversion. These are teaching transformations, not UCI facts.
