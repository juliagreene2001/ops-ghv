# Sensitive-input exclusion experiment

Status: an experiment is authorized; final policy acceptance and member
review remain pending. Source and offline contract tests are prepared.
Do not build, train or start services until the separate workload gate clears.

Base: `400414178990b847684656d30f862d2da3fcb8af`.
Branch: `ali/credit-sensitive-exclusion`.

## Change under test

`FEATURES` keeps the twenty-field form and collection contract unchanged.
`MODEL_FEATURES` excludes `age`, `personal_status_sex` and `foreign_worker`.
Both model recipes, the offline card, the scoring API and reason generation
use only those seventeen inputs. The card still reads all original fields
to report the same groups. Thresholds, seed, split, folds and model
hyperparameters are unchanged.

The scorer rejects missing/extra fields, including audit-only fields, with
validation errors. The decider sends only model inputs and stores only those
inputs in the loan book. The batch validates book entries before sending
them; a legacy twenty-field book is rejected rather than sent. Use a fresh
isolated project or plan an explicit book migration; no migration is supplied.

The existing hashed `features` JSON stores a format marker and separate
`model_inputs` and `audit_only` objects. Audit display labels both groups and
continues reading the old flat format. Hash fields, SQL columns and erasure
semantics are unchanged: both groups are hash-covered and erased together.
This logical separation does not implement independent database permissions,
access auditing, a new retention policy or a legal basis for collection.
The gateway's existing transient application record still carries the full
validated form to the decider; protected fields are not claimed to exist
only in PostgreSQL. That collection path and its retention need their own
governance review before any real use.

Versions to be trained after the gate:

- `gbm-2026.11.1-no-sensitive`
- `scorecard-2026.11.1-no-sensitive`

`models.json` will record the ordered model inputs and audit-only fields for
both artifacts. These source version assignments are not evidence that the
artifacts have already been fitted or served.

## Build isolation

Use the overlay to preserve the baseline image and keep all five Python
services on the same variant image:

```bash
docker compose -p ops-ghv-l03-sensitive-exclusion \
  -f compose.yaml -f compose.experiment.yaml build scorer
```

This is a prepared command, not a completed build. Record the resulting
image ID, package inventory and artifact hashes before measuring both cards.
No application-stack launch or traffic is authorized by this note. Any later
launch needs its own free loopback ports and project-specific volumes.

## Offline contract tests

The eight tests in `tests/test_sensitive_exclusion.py` use fake estimators,
mocked Redis/HTTP/audit dependencies and a synthetic legacy audit fixture.
They do not fit models, connect to Redis/PostgreSQL or start the application.
The form-schema and legacy-hash fixtures were exported from the pinned
baseline image. A model-input positive control ensures the scoring probe can
change its result; changing only excluded fields leaves its score/decision/
letter unchanged while the audit records retain their changed values.

The test environment is the preserved baseline image with variant source and
tests mounted read-only, network disabled and a temporary writable `/tmp`.
Its loaded baseline artifacts are replaced by test probes where scoring is
exercised. A passing result is a contract check, not fitted-model validation.

After the training gate, additionally verify both real artifacts accept
seventeen features, their names/versions match the manifest, protected-field
perturbations leave their scores/reasons unchanged, and both complete card
outputs use the same evaluation protocol as the frozen baseline. Compare
overall and group results without treating a small AUC change as statistical
significance. Excluding direct inputs does not remove proxies or establish
fairness, and historical/oversampled dataset limitations still apply.

`tests/test_fitted_exclusion.py` implements the post-build artifact and
1,000-row invariance checks, with included-input positive controls, plus
eight full-form pairs through each real model path with mocked persistence.
It is skipped unless `RUN_FITTED_EXCLUSION_TESTS=1`. These tests do not
replace a real PostgreSQL append/read/verify roundtrip; the existing audit
contract tests use a fixture adapter, and live database evidence is still
pending the separate runtime gate.
