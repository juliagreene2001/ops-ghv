# Guarded manual recovery for provider failures

`llm_recovery.py` handles captured `triage_failed` complaints in the local **stub**
lab. The operator explicitly chooses each replay or a bounded batch. It does not
enable faults, select a degradation level, monitor in a loop, or retry a failed
recovery automatically. Follow the [provider runbook](../docs/runbooks/llm-overloaded.md)
for incident decisions and the [degradation policy](../docs/degradation.md) for
authority and duration limits.

Turning a provider fault off restores future calls; it does not put previously
failed records back into `queue:triage`. This helper enqueues the **original ID**
once, preserving its original receipt time, deadline and expiry. It never submits
a new complaint or extends a deadline to make an outcome appear timely.

## Preconditions and limits

- Run inside the existing `triage` container with `LLM_MODE=stub` and the standard
  `http://llm:8000` stub endpoint. The helper checks these environment settings;
  they are configuration guards, not independent proof of provider health.
- Baseline/capture require all lab faults off and degradation level 1. Replay
  checks the controls atomically with every attempted enqueue.
- Lesson 1 recovery and the Lesson 2 mystery exercise use the same triage
  queue. Replaying old complaints would add work to that queue while the team
  is trying to see what the hidden fault does. Baseline, capture and replay
  (preview and apply) stop if either `mystery:faults` or `mystery:at` exists, including
  a future scheduled incident or incomplete state. The helper does not reveal
  which scenario was chosen or clear its state. Finish the exercise and use its
  normal fault-off procedure before recovery. `status` remains read-only and
  available during the incident. Confirm actual provider recovery and ongoing
  traffic before applying a replay.
- An eligible record must exist as a hash, still be `triage_failed`, match both
  original timestamps in the manifest, have at least **30 minutes remaining TTL**,
  have no recovery marker, and not already be in the triage queue. The 30 minutes
  is an **observation reserve**, not an allowed incident duration or a guarantee
  that processing will finish. Expired deadlines remain expired.
- Baseline/capture use `SCAN`: they are observations over an interval, not an
  atomic incident census. Controls, including mystery state, are checked before
  and after each scan. Capture excludes IDs already failed in the baseline.
  Other failures during the interval can be included; failures arriving later
  can be missed. After in-flight calls settle, review a new capture if needed.
  Reuse the original pre-fault baseline and a new filename; do not edit a manifest.
- Files contain IDs and operational metadata only. The helper does not read
  narratives or customer references. Baseline/manifest files are created with
  mode `0600` and cannot overwrite existing files. The manifest checksum detects
  accidental changes; it is not a signature against a malicious editor.
- The Lua script serializes eligibility checks and enqueueing, including
  concurrent helper calls. This is one-time enqueue protection, not an
  application-level exactly-once guarantee across crashes. A recovery marker
  blocks another attempt even if the worker fails again. Investigate that record
  instead of deleting the marker or resubmitting it.

## Operator workflow

Run the following from the repository root in one shell, against the intended
Compose project. These are manual steps; inspect each result before continuing.
No image rebuild or application dependency change is needed.

### 1. Save a baseline before enabling the rehearsal fault

```bash
recovery_run="$(date -u +%Y%m%dT%H%M%SZ)-$$"
recovery_prefix="/tmp/llm-recovery-$recovery_run"
mkdir -p ../rehearsal-evidence
recovery_evidence=$(mktemp -d "../rehearsal-evidence/llm-recovery-$recovery_run.XXXXXX")
chmod 700 "$recovery_evidence"

docker compose ps
docker compose exec -T gateway python -m lab.faults list
docker compose cp scripts/llm_recovery.py triage:/tmp/llm_recovery.py
docker compose cp triage:/tmp/llm_recovery.py "$recovery_evidence/llm_recovery.py"
docker compose exec -T triage python /tmp/llm_recovery.py baseline \
  --output "$recovery_prefix-baseline.json"
docker compose cp "triage:$recovery_prefix-baseline.json" "$recovery_evidence/baseline.json"
```

Stop if any command fails. Preserve these shell variables or write their values
into your rehearsal notes. Record the baseline count; pre-existing failures are
excluded from this rehearsal's recovery set. Run the approved fault rehearsal
and rollback in the runbook, recording actual start/stop times.

### 2. Capture and preview after recovery of the provider

Confirm all faults are off, level 1 is restored, and in-flight calls have settled.
The capture freezes candidate IDs; it does not prove which fault caused them.

```bash
docker compose exec -T gateway python -m lab.faults list
docker compose exec -T triage python /tmp/llm_recovery.py capture \
  --baseline "$recovery_prefix-baseline.json" \
  --output "$recovery_prefix-failed.json"
docker compose cp "triage:$recovery_prefix-failed.json" "$recovery_evidence/manifest.json"
docker compose exec -T triage python /tmp/llm_recovery.py replay \
  --manifest "$recovery_prefix-failed.json" --batch-size 20 \
  > "$recovery_evidence/preview.json"
cat "$recovery_evidence/preview.json"
```

Without `--apply`, `replay` is a read-only preview. It returns explicit rejection
reasons or `eligible`; no queue entry or recovery marker is written. A batch stops
after the requested number of eligible records, so this preview is not necessarily
the whole manifest. Use `status` without `--id` to inspect every captured ID.

### 3. Apply one canary, then inspect its outcome

Choose an eligible ID from the preview and replace the placeholder below. The
helper rejects IDs outside the frozen manifest. `--apply` is the explicit write
step; it rechecks the guards rather than relying on the earlier preview.

```bash
recovery_id=PASTE_ONE_ELIGIBLE_ID
docker compose exec -T triage python /tmp/llm_recovery.py replay \
  --manifest "$recovery_prefix-failed.json" --id "$recovery_id" --apply \
  > "$recovery_evidence/canary-replay.json"
cat "$recovery_evidence/canary-replay.json"
docker compose exec -T triage python /tmp/llm_recovery.py status \
  --manifest "$recovery_prefix-failed.json" --id "$recovery_id"
```

`queued`, `recovery_queued`, and `routed` are intermediate states. Inspect again
after allowing processing time. A successful canary enqueue does not prove an
answer was delivered. Before expanding, check the canary's status and unchanged
timestamps, and verify that the provider remains healthy. If it fails again,
stop and review rather than automatically retrying.

### 4. Explicitly apply a bounded batch and save all outcomes

Choose a batch of 1–20 eligible records; the example uses 3. Records are considered
in sorted ID order. Already-attempted or otherwise ineligible records are reported
and skipped; they do not consume the batch allowance. Review the preview before
the separate apply command.

```bash
recovery_batch=3
docker compose exec -T triage python /tmp/llm_recovery.py replay \
  --manifest "$recovery_prefix-failed.json" --batch-size "$recovery_batch"
docker compose exec -T triage python /tmp/llm_recovery.py replay \
  --manifest "$recovery_prefix-failed.json" --batch-size "$recovery_batch" --apply \
  > "$recovery_evidence/batch-$(date -u +%Y%m%dT%H%M%SZ).json"

recovery_status="$recovery_evidence/status-$(date -u +%Y%m%dT%H%M%SZ).json"
docker compose exec -T triage python /tmp/llm_recovery.py status \
  --manifest "$recovery_prefix-failed.json" > "$recovery_status"
cat "$recovery_status"
```

Each JSON result includes aggregate `counts`; status also includes every selected
record. Repeat **status only** as needed and preserve a dated final snapshot before
the records expire. Do not equate aggregate `answered` counts with timely success:
verify every record has `status=answered`, `timestamps_match_capture=true`, and
inspect `answered_at`, `due_at` and `within_deadline`. Report late answers as late.
Missing/expired records are `missing_or_expired_unresolved`, not recovered.
`replay_failed_needs_review` requires operator review. A complete captured set
does not establish that the capture included the whole incident.

The helper/baseline/manifest copies and dated replay/status outputs survive
container recreation in the host evidence directory. Keep this directory outside
Git; reference a reviewed, concise result in the runbook rather than publishing raw
IDs. For a later capture, preserve a separate manifest and its associated outputs.

## Isolated tests

The test environment is separate from application requirements and Docker. From
the repository root, with Python 3.12 and `uv` available:

```bash
recovery_test_dir=$(mktemp -d /tmp/ops-ghv-recovery-tests.XXXXXX)
uv venv --python 3.12 "$recovery_test_dir/venv"
uv pip install --python "$recovery_test_dir/venv/bin/python" -r tests/requirements-recovery.txt
"$recovery_test_dir/venv/bin/python" tests/test_llm_recovery.py
```

These tests execute the actual Lua through `fakeredis[lua]`/Lupa, without a Redis
server or Docker. They cover one-time enqueue under concurrent calls, original
timestamps and exact expiry preservation, write-free previews/rejections,
manifest selection and integrity checks, baseline/capture privacy and file
handling, and unresolved/late status semantics. This is isolated verification,
not evidence of successful processing in the running lab.

## Retention helpers

`phoenix_retention.py` previews the local lab's policy, then changes it only with
`--apply` and the reviewed plan ID. `cleanup_raw_exports.py` previews seven-day
cleanup in a marked, dedicated raw-export root; apply requires its unchanged
plan ID. Neither helper is a background scheduler. See
[the retention procedure](../docs/retention.md) for scope, activation timing,
physical-deletion limits and the unresolved Docker stdout age limit.

Their isolated standard-library tests are `python3 tests/test_retention_helpers.py`.
