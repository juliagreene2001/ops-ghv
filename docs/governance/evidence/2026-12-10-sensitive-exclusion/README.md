# Sensitive-exclusion measurement — 2026-12-10

The project owner accepted the policy after this experiment: exclude age,
combined personal status/sex and foreign-worker fields from scoring in both
models, while retaining separate audit-only fields. The later isolated runtime
passed 63/63 checks on eight manual applications. Independent human approval
and baseline promotion remain separate gates; the fitting measurement itself
started no application stack.

`gbm-card.txt` and `scorecard-card.txt` are complete unchanged stdout.
`comparison.json` contains the printed figures and all group deltas;
`provenance.json`, `model-artifacts.json`, `installed-packages.txt` and
`build.log` identify the source, image, training and artifacts.
`fitted-tests.log` records ten passed checks, including real-artifact invariance
and positive controls. Database persistence in those tests was mocked.

## Reproducing the source

Use a separate checkout of the teaching labs repository at
`400414178990b847684656d30f862d2da3fcb8af`. From its root, apply `source.patch`
and copy the contents of `new-source-files/l03-governance/` into that checkout's
`l03-governance/`. The patch modifies lab code only in that separate lab;
this group repository does not replace its complaint application with credit code.
The included fixtures contain a form schema and a synthetic legacy audit record,
not dataset or fitted-model files.

From the resulting `l03-governance` folder, the prepared experiment command is:

```bash
docker compose -p ops-ghv-l03-sensitive-exclusion -f compose.yaml -f compose.experiment.yaml build scorer
docker compose -p ops-ghv-l03-sensitive-exclusion -f compose.yaml -f compose.experiment.yaml run --rm --no-deps -T scorer python -m lab.card
docker compose -p ops-ghv-l03-sensitive-exclusion -f compose.yaml -f compose.experiment.yaml run --rm --no-deps -T scorer python -m lab.card --model scorecard
```

Run the included tests in that built image with `/app/tests` mounted read-only,
network disabled, writable temporary `/tmp`, and
`RUN_FITTED_EXCLUSION_TESTS=1 python -m unittest discover -s /app/tests -v`.
The experiment overlay keeps all five Python roles on a distinct variant tag.
A build or card command does not authorize a service launch or a production
release. Preserve the baseline image separately before further experiments.

The full local run receipt also preserves exact commands, times and original
source snapshots. The measured source was an uncommitted experimental worktree;
the base commit, patch hash and complete file hashes identify its bytes.

## Isolated runtime evidence

`runtime-receipt.json` records actual application acceptance/completion, both
model versions, strict APIs, PostgreSQL audit append/read/chain verification,
seventeen-input books and successful batch scoring, followed by level-1
restoration. These eight manual cases are contract and persistence evidence,
not an accuracy, SLO or matured-loan estimate. The five candidate services
were subsequently stopped with volumes preserved; the baseline was unchanged.

`runtime-check.py` is the executable check payload. `runtime-plan.md` and the
pinned Compose overlay identify the isolated scope. `runtime-runner.py` is
**captured historical orchestration evidence**, not a portable standalone
runner: its relative filenames require the original external directory layout.
For reproduction, first recreate the separate source checkout using the patch
and tests above, build or resolve the identified image, then stream the check
payload to that isolated gateway following the plan. Do not execute the
historical runner against an arbitrary working directory.

The verified source was subsequently committed as `e23029dc68e432ee0a03d5ade4bb1fc80a209911`
on `ali/credit-sensitive-exclusion`, with the exact measured file bytes
unchanged. This local commit is not a publication or human approval.

The [reconstruction check](reproduction-check.json) applied the patch at the
pinned base and copied the included new source files; all fifteen changed
files were byte-identical to the verified commit. It did not rebuild the
image or rerun training.
