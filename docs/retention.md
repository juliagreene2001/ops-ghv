# Local telemetry and raw-export retention

Ali approved **24-hour retention for local raw traces and logs**, **seven days for raw diagnostic exports**, and keeping reviewed hand-in evidence. The code and configurations below are prepared; they have **not been activated against the running exercise**, and no real data has been deleted. This is eligibility for scheduled deletion, not a claim that every physical copy disappears at an exact age.

## The supported controls, verified against the pinned versions

| Data | Prepared enforcement | Remaining limit |
|---|---|---|
| Tempo traces, including LLM content | Existing `block_retention: 24h` | Compaction, storage and outage lag; copies in Phoenix or exported files have their own policy. |
| Loki 3.7.10 logs | TSDB/v13 and 24h index period; `retention_period: 24h`, Compactor retention enabled, filesystem delete-request store; `max_query_lookback: 24h` | Lookback limits queries, not physical storage. Retention scans and the configured **2h delay after marking** precede chunk deletion; backlog/outages can delay it further. |
| Phoenix 21.1.0 LLM traces | Default policy `maxDays: 1`, hourly UTC schedule `0 * * * *`; helper checks the lab's `default` project before apply | Sweeper runs on the hour and deletes by **trace start time**; normal scheduling alone can add almost an hour. This is SQL deletion, not forensic erasure of SQLite/WAL/backups. |
| Prometheus metrics | Existing seven-day retention | These metrics are not the raw LLM message stores. |
| Raw diagnostic exports | Explicit cleanup of marked `rehearsal-evidence/l02-upgrade/raw/`, older than seven days by file mtime | Preview first; no automatic scheduler installed. Late execution, modification or copying can extend actual retention. No secure-erasure claim. |
| Reviewed hand-in evidence | Kept outside the raw root, in reviewed documents or sibling `reviewed/` | Excluded from raw-export deletion. Review/minimise content before retaining it. |
| Docker stdout/stderr copies | **Unresolved age-based enforcement; logging stays enabled** | Standard `json-file`/`local` drivers rotate by size/count, not age. A 24h TTL for these copies is not implemented by this change. |

The upstream [Loki retention documentation](https://grafana.com/docs/loki/latest/operations/storage/retention/) describes the Compactor and delayed chunk removal. It also warns that retention-period changes are not retroactive: do not claim the new setting deletes previously ingested logs; inventory their disposition separately during migration. The proposed local configuration is based on [the exact v3.7.10 source](https://github.com/grafana/loki/blob/v3.7.10/cmd/loki/loki-local-config.yaml), preserving its filesystem layout and schema; [the pinned Compactor config](https://github.com/grafana/loki/blob/v3.7.10/pkg/compactor/config.go) supports the added controls. A durable Loki volume is proposed so deletion markers survive recreation. The locally installed image inspected for this review was `sha256:a2a64cb6d64855d13a4578581de191bebce9e6722fdddaa22f0904e698d3697b`.

Phoenix's [retention documentation](https://arize.com/docs/phoenix/settings/data-retention) supports default/project policies and scheduled cleanup. The inspected 21.1.0 image identifies source revision `b73ed44a9245d8a002000711f3b68a5e919b31c1` (image `sha256:9566f0b6fb8b3051d4c50718b84af513af4a980279f98ebbddd38c6d70a22b53`). Its [startup facilitator](https://github.com/Arize-ai/phoenix/blob/b73ed44a9245d8a002000711f3b68a5e919b31c1/src/phoenix/db/facilitator.py#L475) **does not update an existing Default policy** and initializes a missing policy with a weekly schedule. Therefore `PHOENIX_DEFAULT_RETENTION_POLICY_DAYS=1` alone is insufficient. The [supported GraphQL mutation](https://github.com/Arize-ai/phoenix/blob/b73ed44a9245d8a002000711f3b68a5e919b31c1/src/phoenix/server/api/mutations/project_trace_retention_policy_mutations.py#L151) changes both rule and schedule; the [sweeper](https://github.com/Arize-ai/phoenix/blob/b73ed44a9245d8a002000711f3b68a5e919b31c1/src/phoenix/server/retention.py#L35) runs hourly. The [deletion rule](https://github.com/Arize-ai/phoenix/blob/b73ed44a9245d8a002000711f3b68a5e919b31c1/src/phoenix/db/types/trace_retention.py#L15) uses trace start time; SQLite summary caches may remain stale for up to an hour, so a summary count alone cannot verify deletion.

## Activation after the exercise

Runtime proposals are staged outside Git at `../rehearsal-evidence/l02-upgrade/retention-proposal/`: the Compose overlay, Loki configuration, raw-root marker and preparation notes. They deliberately leave the current `compose.yaml` untouched while the incident runner needs it for rollback.

1. Finish the mystery, perform its normal reveal/rollback, and preserve the evidence required for the exercise and ongoing measurement. Do not query hidden incident state as part of retention work.
2. Review and integrate the proposed Loki configuration/Compose overlay. Preserve the existing loopback ports and project name. The new Loki/Phoenix volume declarations **do not migrate existing ephemeral data**: plan and verify the required state copy or capture before service recreation. Do not use global Docker prune or delete another project's containers/volumes.
3. The proposed Loki file passed the pinned 3.7.10 binary's `-verify-config=true` check in a temporary network-disabled, read-only container with an ephemeral `/tmp` and no existing data volumes. Revalidate if that file changes. This proves configuration acceptance, not completed expiry. Recreate only the reviewed services, after the evidence/state-preservation step.
4. Configure and verify the Phoenix policy below. The helper does not require restarting Phoenix. The proposed environment setting protects initialization of a fresh database, but the hourly policy still needs verification after fresh initialization. The proposed Phoenix working directory/volume makes the database and policy durable once explicitly migrated.
5. Later verify expiry against synthetic old/new test data in an isolated store, then check the live policy without deleting incident evidence early. Record sweep time, failure/backlog signals and storage limitations. Configuration verification is not completed deletion verification.

### Data-preserving order for that maintenance window

The detailed command checklist is staged beside the proposals as `activation-plan.md`. The required order is:

1. Close the actual measurement interval and finish the required complaint follow-up. Save its start/end times, metric snapshots, trace IDs and trace-completeness evidence. Export each relevant container's stdout/stderr with `docker logs --timestamps --since ... --until ...` **before** removing/recreating it; retain current logging throughout measurement. Put these diagnostic exports in the marked raw area and review the hand-in summary separately.
2. Record the current Loki/Phoenix container IDs, selected storage settings and original configuration revision. After evidence collection finishes, stop telemetry producers, allow the collector to finish exports, then stop the collector and the two stores. Keep Redis and the existing Tempo/Prometheus volumes intact. Record the planned-maintenance interval; it affects the simulated platform and is not ordinary baseline traffic.
3. From the stopped containers, copy the **whole** Loki `/tmp/loki` directory and Phoenix working directory, including SQLite sidecar files. The pinned root-user image defaults to `/root/.phoenix`; confirm the effective path after the exercise before copying. Do not copy a live SQLite database and call it a consistent backup. Save file sizes/checksums and a few pre-migration lookup IDs without printing message content.
4. Create empty project-scoped `loki-data` and `phoenix-data` volumes; restore the cold copies into them and compare the manifests. Loki's restored files must be writable by UID/GID 10001, Phoenix's by its pinned UID 0. The proposed destinations are `/tmp/loki` and `/phoenix-data`. Refuse a non-empty or unrelated volume instead of overwriting it.
5. Start only the two reviewed backends with the overlay and unchanged loopback bindings. Verify the retained lookup examples before restarting producers. Preview/apply/read back the Phoenix policy; start the collector, verify it can export, then resume the existing application containers. Check a fresh complete trace/log link and the original SLO dashboard. Keep the cold backups under the seven-day raw-export policy until reviewed verification completes.

If migration verification fails, stop the new backends and preserve both copies for diagnosis. Restore the cold backups with the saved original configuration before resuming producers; do not silently start an empty store and describe it as a migration. No step above has been executed by preparing this change.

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
