# Local telemetry and raw-export retention

Ali approved **24-hour retention for local raw traces and logs**, **seven days for raw diagnostic exports**, and keeping reviewed hand-in evidence. Loki and Phoenix retention configurations were **activated on 10 December 2026**, with the original application and collector processes preserved. Historical lookups and Phoenix's policy readback passed. Two earlier preparation failures were restored before data-store replacement. These controls establish eligibility for scheduled deletion, not proof of a completed expiry sweep or that every physical copy disappears at an exact age. Docker stdout age enforcement and legacy exports remain explicit gaps below.

## The supported controls, verified against the pinned versions

| Data | Current enforcement | Remaining limit |
|---|---|---|
| Tempo traces, including LLM content | Existing `block_retention: 24h` | Compaction, storage and outage lag; copies in Phoenix or exported files have their own policy. |
| Loki 3.7.10 logs | TSDB/v13 and 24h index period; `retention_period: 24h`, Compactor retention enabled, filesystem delete-request store; `max_query_lookback: 24h` | Lookback limits queries, not physical storage. Retention scans and the configured **2h delay after marking** precede chunk deletion; backlog/outages can delay it further. |
| Phoenix 21.1.0 LLM traces | Default policy `maxDays: 1`, hourly UTC schedule `0 * * * *`; helper checks the lab's `default` project before apply | Sweeper runs on the hour and deletes by **trace start time**; normal scheduling alone can add almost an hour. This is SQL deletion, not forensic erasure of SQLite/WAL/backups. |
| Prometheus metrics | Existing seven-day retention | These metrics are not the raw LLM message stores. |
| Raw diagnostic exports | Explicit cleanup of marked `rehearsal-evidence/l02-upgrade/raw/`, older than seven days by file mtime | Preview first; no automatic scheduler installed. Late execution, modification or copying can extend actual retention. No secure-erasure claim. |
| Reviewed hand-in evidence | Kept outside the raw root, in reviewed documents or sibling `reviewed/` | Excluded from raw-export deletion. Review/minimise content before retaining it. |
| Docker stdout/stderr copies | **Unresolved age-based enforcement; logging stays enabled** | Standard `json-file`/`local` drivers rotate by size/count, not age. A 24h TTL for these copies is not implemented by this change. |

The upstream [Loki retention documentation](https://grafana.com/docs/loki/latest/operations/storage/retention/) describes the Compactor and delayed chunk removal. It also warns that retention-period changes are not retroactive: do not claim the new setting deletes previously ingested logs; inventory their disposition separately during migration. The active [local configuration](../loki/retention.yaml) is based on [the exact v3.7.10 source](https://github.com/grafana/loki/blob/v3.7.10/cmd/loki/loki-local-config.yaml), preserving the relative filesystem layout and schema while relocating the verified source `/loki` to the new `/tmp/loki` destination; [the pinned Compactor config](https://github.com/grafana/loki/blob/v3.7.10/pkg/compactor/config.go) supports the added controls. A durable Loki volume preserves deletion markers across recreation. The locally installed image inspected for this review was `sha256:a2a64cb6d64855d13a4578581de191bebce9e6722fdddaa22f0904e698d3697b`.

Phoenix's [retention documentation](https://arize.com/docs/phoenix/settings/data-retention) supports default/project policies and scheduled cleanup. The inspected 21.1.0 image identifies source revision `b73ed44a9245d8a002000711f3b68a5e919b31c1` (image `sha256:9566f0b6fb8b3051d4c50718b84af513af4a980279f98ebbddd38c6d70a22b53`). Its [startup facilitator](https://github.com/Arize-ai/phoenix/blob/b73ed44a9245d8a002000711f3b68a5e919b31c1/src/phoenix/db/facilitator.py#L475) **does not update an existing Default policy** and initializes a missing policy with a weekly schedule. Therefore `PHOENIX_DEFAULT_RETENTION_POLICY_DAYS=1` alone is insufficient. The [supported GraphQL mutation](https://github.com/Arize-ai/phoenix/blob/b73ed44a9245d8a002000711f3b68a5e919b31c1/src/phoenix/server/api/mutations/project_trace_retention_policy_mutations.py#L151) changes both rule and schedule; the [sweeper](https://github.com/Arize-ai/phoenix/blob/b73ed44a9245d8a002000711f3b68a5e919b31c1/src/phoenix/server/retention.py#L35) runs hourly. The [deletion rule](https://github.com/Arize-ai/phoenix/blob/b73ed44a9245d8a002000711f3b68a5e919b31c1/src/phoenix/db/types/trace_retention.py#L15) uses trace start time; SQLite summary caches may remain stale for up to an hour, so a summary count alone cannot verify deletion.

## Starting a fresh lab and migrating an existing one

The persistent storage and Loki configuration are now included in [compose.yaml](../compose.yaml). Its rendered configuration was checked to match the successfully activated overlay exactly; integrating it did not recreate any running process. A fresh lab still needs the Phoenix policy preview/apply/readback below to select the hourly schedule. The [migration overlay](../compose.retention.yaml) records the settings used during maintenance and is now redundant with the base configuration.

For an **existing ephemeral lab**, do not simply start the new Compose file: new volume declarations do not copy old container data. The attended migration runner, cold backups and command evidence remain outside Git at `../rehearsal-evidence/l02-upgrade/retention-proposal/` and the marked raw root. The following checklist describes that transition; it is not an instruction to rerun migration on already migrated volumes.

1. Finish the mystery, perform its normal reveal/rollback, and preserve the evidence required for the exercise and ongoing measurement. Do not query hidden incident state as part of retention work.
2. Review and integrate the proposed Loki configuration/Compose overlay. Preserve the existing loopback ports and project name. The new Loki/Phoenix volume declarations **do not migrate existing ephemeral data**: plan and verify the required state copy or capture before service recreation. Do not use global Docker prune or delete another project's containers/volumes.
3. The proposed Loki file passed the pinned 3.7.10 binary's `-verify-config=true` check in a temporary network-disabled, read-only container with an ephemeral `/tmp` and no existing data volumes. Revalidate if that file changes. This proves configuration acceptance, not completed expiry. Recreate only the reviewed services, after the evidence/state-preservation step.
4. Configure and verify the Phoenix policy below. The helper does not require restarting Phoenix. The proposed environment setting protects initialization of a fresh database, but the hourly policy still needs verification after fresh initialization. The proposed Phoenix working directory/volume makes the database and policy durable once explicitly migrated.
5. Later verify expiry against synthetic old/new test data in an isolated store, then check the live policy without deleting incident evidence early. Record sweep time, failure/backlog signals and storage limitations. Configuration verification is not completed deletion verification.

### Data-preserving order for that maintenance window

The detailed command checklist is staged beside the proposals as `activation-plan.md`. The required order is:

1. Close the actual measurement interval and finish the required complaint follow-up. Save its start/end times, metric snapshots, trace IDs and trace-completeness evidence. Export each relevant container's stdout/stderr with `docker logs --timestamps --since ... --until ...` **before** removing/recreating it; retain current logging throughout measurement. Put these diagnostic exports in the marked raw area and review the hand-in summary separately.
2. Record the current producer, collector and Loki/Phoenix container IDs, selected storage settings and original configuration revision. After all timed runs and required cohort follow-up finish, **pause** `world` first and the other four producers (`report`, `gateway`, `triage`, `drafter`) immediately afterwards. Preserve these exact processes; do not stop/recreate them. Allow the collector to drain while stores remain live, inspect accepted/export/error/queue evidence, then pause that same collector process to preserve any remaining memory buffers. Cold-stop only Loki and Phoenix. Keep Redis and existing Tempo/Prometheus volumes intact. Record the maintenance interval; it affects the simulated platform and is not ordinary baseline traffic.
3. From the stopped containers, copy the **whole** verified source directory (this running Loki image uses `/loki`) and Phoenix working directory, including SQLite sidecar files. The pinned root-user image defaults to `/root/.phoenix`; confirm the effective path after the exercise before copying. Do not copy a live SQLite database and call it a consistent backup. Save file sizes/checksums and a few pre-migration lookup IDs without printing message content.
4. Create empty project-scoped `loki-data` and `phoenix-data` volumes; restore the cold copies into them and compare the manifests. Loki's restored files must be writable by UID/GID 10001, Phoenix's by its pinned UID 0. The proposed destinations are `/tmp/loki` and `/phoenix-data`. Refuse a non-empty or unrelated volume instead of overwriting it.
5. Start only the two reviewed backends with the overlay and unchanged loopback bindings. Verify retained lookup examples. Preview/apply/read back the Phoenix policy; unpause the unchanged collector and verify export recovery, then unpause the original drafter, triage, gateway and report containers, with world last. Check a fresh complete trace/log link and the original SLO dashboard. Verify producer IDs/start times are unchanged. Keep cold backups under the seven-day raw-export policy until reviewed verification completes.

If migration verification fails **before any ingestion resumes**, stop the new backends and preserve both copies for diagnosis. Restore the cold backups with the saved original configuration before resuming producers. **After the first unpause, preserve current stores and repair forward**: a cold rewind could discard newly ingested data. The runner refuses that rewind and attempts to unpause every captured original process even if an intermediate check fails.

This process-preservation detail matters: [world's event loop](../lab/world.py)
removes an event from Redis before submitting pickup work to its in-memory
thread pool. Stopping it can lose claimed work, even after an earlier
frozen incident cohort has finished, because fresh traffic continues.
[Docker pause](https://docs.docker.com/reference/cli/docker/container/pause/)
suspends processes; it does not freeze wall-clock deadlines, Redis TTLs or
socket timeouts. Prepare all files/volumes and verification commands before
the short pause, record its actual duration, and follow affected work after
resume without resetting deadlines. The collector has no persistent queue
storage configured, so stopping it without verified drain can also lose
buffered telemetry; pausing preserves its memory but does not guarantee
that already in-flight network requests succeed on resume.

## Preview and apply the Phoenix policy

The helper only queries policy metadata and project names/IDs; it does not fetch traces, logs, Redis or fault state. It accepts a literal loopback endpoint, follows no redirects, requires exactly the lab's `default` project using the Default policy, and refuses a changed plan. Custom policies or extra projects require a separate reviewed change. It never sets `addProjects` on the default policy.

```bash
python3 scripts/phoenix_retention.py --endpoint http://127.0.0.1:6007
# Review the current policy and proposed_input, then copy that preview's plan_id.
python3 scripts/phoenix_retention.py --endpoint http://127.0.0.1:6007 \
  --apply --plan-id PASTE_REVIEWED_PLAN_ID
```

Apply changes the policy and reads it back; it does not run an immediate deletion or claim an expiry sweep occurred. A policy change can cause old data to be deleted by the next scheduled sweep. Do not apply it during the active exercise.

## Seven-day raw exports

After the exercise, inventory current raw exports before moving them. The existing mixed evidence directory contains plans, scripts and reviewed material as well as raw data, so it must **never** be designated as a cleanup root. Use a dedicated `raw/` directory beneath `rehearsal-evidence/l02-upgrade/`, with `.ops-ghv-raw-exports.json` containing:

```json
{"project": "ops-ghv", "kind": "raw-diagnostics", "retention_days": 7}
```

The staged marker template is provided for that purpose. Do not move or delete existing files as part of activation without the inventory review. Store reviewed hand-in material in sibling `reviewed/` or the reviewed repository documents. A reviewed item is not made safe to retain merely by renaming it.

```bash
python3 scripts/cleanup_raw_exports.py
# Review candidates/skips; then use exactly the returned plan_id.
python3 scripts/cleanup_raw_exports.py --apply --plan-id PASTE_REVIEWED_PLAN_ID
```

The default is read-only. Apply deletes only old, singly linked regular files in the marked raw root; no directory removal, symlink following or Docker-file access is performed. Retained subdirectories (`reviewed`, `hand-in`, `handin`, `submission`, `retained`) are skipped even if placed inside raw. A different candidate set or changed file metadata invalidates the plan; each deletion rechecks identity and age. A failure stops the batch and reports any files already removed; cleanup is not an atomic transaction. Keep exporters/writers quiescent during apply. Age is measured from last modification, **not the original event timestamp**; do not claim a strict seven-day maximum when files are copied/touched or cleanup runs late. The tool does not delete reviewed evidence, current mixed-directory exports, backups or copies elsewhere.

No unattended cleanup job is installed. At the end of each lab session, review whether cleanup is due; a scheduled run can be added later with the same scope and reviewed policy. Do not place the cleanup report inside the raw root between preview and apply, because that changes the plan's root identity.

## Docker logs: an explicit exception to resolve

Docker documents [size/count rotation for `json-file`](https://docs.docker.com/engine/logging/drivers/json-file/) and [the `local` driver's size/count options](https://docs.docker.com/engine/logging/drivers/local/); neither supplies an age TTL. Editing/truncating Docker-managed log files directly is unsupported. Setting a small size cap would not enforce 24 hours and could remove useful logs early, so this preparation does not silently substitute one or disable stdout.

For short attended lab sessions, the practical next step is to retain the necessary reviewed evidence, put temporary diagnostic exports under the seven-day raw policy, and remove/recreate **only the finished lab's containers** at session end while preserving the deliberately retained volumes. This requires an explicit lifecycle step and still is not forensic disk erasure. If the lab must run continuously with a strict stdout age limit, choose an age-aware logging destination and review its local-buffer behaviour separately. Until that is implemented and verified, report Docker stdout copies as an enforcement gap.

## Isolated verification

```bash
python3 tests/test_retention_helpers.py
```

Tests use temporary synthetic files and mocked GraphQL responses. They exercise preview safety, scope/marker checks, age boundaries, retained evidence, symlinks/hardlinks, changed plans, project-policy scope and post-write verification. They do not contact or delete data from the running lab.

## First maintenance attempt, 2026-12-10

The application and collector processes were paused from 20:24:21.380
to 20:24:50.682 CET (29.302 seconds). The copy from `/tmp/loki` failed:
the actual image's bundled configuration uses `/loki`. The runner
restarted the original Loki/Phoenix containers and unpaused the same
application/collector processes. Their IDs and start times were unchanged;
the stores' start times advanced. No new-volume data migration or Phoenix
policy change occurred. Only the two verified empty, owned destination
volumes were removed before retry preparation.

The first post-restoration check found all 871 pending complaint records
present, original timestamps unchanged, truth metadata present and no new
failures. Of those, 256 had answered and 615 remained routed. This snapshot
is not final recovery or proof of no deadline impact. Preserve the frozen
cohort for follow-up. The corrected procedure verifies actual bundled
and effective storage paths before pausing and uses `/loki` for the
original-configuration rollback mount; the new configured destination
remains `/tmp/loki`.

## Second attempt and successful activation

The second pause was **20:32:12.322–20:32:40.687 CET** (28.365 seconds).
Both cold backups were captured, but SQLite could not inspect the Phoenix
WAL-mode database on a read-only mount. No destination restore or policy
change had occurred. The original stores resumed. The corrected verifier
copies the complete cold directory into disposable writable tmpfs, including
any WAL/SHM files, checks the copy, reads it with SQL writes prohibited, and
verifies that the original backup hashes remain unchanged. It passed both
the actual backup and a synthetic database with committed WAL-only data.

The third attempt succeeded: **20:39:03.741–20:39:51.853 CET**,
**48.112 seconds** paused. Both restored file manifests matched their cold
backups. The historical Loki lookup and Phoenix trace/span counts and
sampled IDs survived; the Default policy read back as one day with hourly
UTC schedule `0 * * * *`. Only Loki and Phoenix were recreated. Eleven
other processes retained their IDs/start times, and all thirteen services
were running and unpaused afterward.

The initial check covered **876 pending complaints** with no missing
records, changed original timestamps, lost truth metadata or new failed
states. Eventual answers and deadlines are a separate cohort follow-up;
this initial check is not a claim of no customer impact. The earlier
attempts' cohorts overlap, so their counts must not be added as distinct
complaints. See the [reviewed activation receipt](exercises/evidence/2026-12-10-retention-activation.json)
and the [fresh telemetry check](exercises/evidence/2026-12-10-retention-telemetry.json).

The selected post-maintenance complaint later answered at **20:49:16.517
CET**, within its original deadline. The independent capture at
20:49:24.704 found eleven connected Tempo spans including the answer,
linked logs for all four stages, and both LLM spans in Phoenix. This is
one verified lifecycle, not coverage of every complaint. This later check
ran while the separate credit lab was active; it is distinct from the
frozen light-workload snapshot. [Reviewed answer receipt](exercises/evidence/2026-12-10-retention-answer.json).

## Maintenance cohort follow-up completed

All three captured cohorts were followed to an answer without changing
receipt or deadline timestamps. They overlap; their union contains **2,324
distinct complaints**, all answered: **2,245 within deadline and 79 late**.
No missing record, lost truth metadata, new failed state or inconsistent
deadline flag was found in the captured cohorts.

| Maintenance attempt | Pending cohort | Within deadline | Late | First observed fully answered, CET |
|---|---:|---:|---:|---|
| First, restored original stores | 871 | 824 | 47 | 20:48:07.209 |
| Second, restored original stores | 868 | 819 | 49 | 20:54:39.913 |
| Third, retention activated | 876 | 833 | 43 | 20:59:11.926 |

All 79 late complaints in the distinct union carried the dataset's
pre-existing `late=true` flag; all 2,245 with `late=false` answered within
their deadlines. This is a descriptive observation, not a counterfactual
proof that maintenance had no effect. These cohorts cover work pending
at the frozen checkpoints, not every platform receipt or the PSD2 SLI
denominator. The last answer in the final cohort occurred at 20:58:43.793
CET; 20:59:11.926 is the observation time, not the exact recovery time.
[Reviewed cohort counts, checks and raw-file hashes](exercises/evidence/2026-12-10-retention-cohorts.json).
