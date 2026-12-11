"""Guarded manual recovery for the lab stub: capture, preview, replay, inspect.

Run inside the existing triage container. Does not resubmit complaints,
extend expiry, reset deadlines, or retry a recovery that already failed.
Only replay --apply writes Redis. Baseline and capture write metadata-only files.
"""

import argparse
import hashlib
import json
import math
import os
import re
import time
from collections import Counter

KIND = "ops-ghv-failed-capture-v1"
FIELDS = ("status", "received_at", "due_at", "team", "answered_at",
          "within_deadline", "llm_recovery_queued_at")
ID_PATTERN = re.compile(r"[0-9a-f]{32}")
MIN_TTL_MS = 30 * 60 * 1000  # observation reserve, not an SLO or a safe fallback limit

# All logical checks happen before the first write. This is one-time enqueue
# protection, not an application-level exactly-once processing guarantee.
REPLAY_LUA = r'''
local function keytype(key) return redis.call('TYPE', key).ok end
-- A scheduled mystery can become active after a preview. Reject any state,
-- including incomplete state, without reading or revealing its chosen fault.
if redis.call('EXISTS', KEYS[5], KEYS[6]) ~= 0 then return 'mystery_present' end
local ft = keytype(KEYS[3])
if ft ~= 'none' and ft ~= 'set' then return 'invalid_faults_key' end
if ft == 'set' and redis.call('SCARD', KEYS[3]) ~= 0 then return 'fault_active' end
local lt = keytype(KEYS[4])
if lt ~= 'none' and lt ~= 'string' then return 'invalid_level_key' end
local level = redis.call('GET', KEYS[4]) or '1'
if level ~= '1' then return 'not_level_1' end
local kt = keytype(KEYS[1])
if kt == 'none' then return 'missing' end
if kt ~= 'hash' then return 'invalid_record_type' end
local qt = keytype(KEYS[2])
if qt ~= 'none' and qt ~= 'list' then return 'invalid_queue_type' end
local received = redis.call('HGET', KEYS[1], 'received_at')
local due = redis.call('HGET', KEYS[1], 'due_at')
if not received or not due or not tonumber(received) or not tonumber(due)
   or tonumber(due) < tonumber(received) then return 'invalid_timestamps' end
if received ~= ARGV[2] or due ~= ARGV[3] then return 'timestamps_changed' end
if redis.call('HEXISTS', KEYS[1], 'llm_recovery_queued_at') == 1 then
    return 'already_attempted'
end
if redis.call('HGET', KEYS[1], 'status') ~= 'triage_failed' then return 'not_failed' end
if redis.call('PTTL', KEYS[1]) < tonumber(ARGV[5]) then return 'insufficient_retention' end
if qt == 'list' and redis.call('LPOS', KEYS[2], ARGV[1]) then return 'already_in_queue' end
if ARGV[6] ~= 'apply' then return 'eligible' end
redis.call('HSET', KEYS[1], 'status', 'recovery_queued',
           'llm_recovery_queued_at', ARGV[4], 'llm_recovery_manifest', ARGV[7])
redis.call('RPUSH', KEYS[2], ARGV[1])
return 'queued'
'''


def fingerprint(value):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def read_json(path):
    with open(path) as file:
        return json.load(file)


def valid_time(value):
    try:
        return math.isfinite(float(value)) and float(value) > 0
    except (TypeError, ValueError):
        return False


def check_environment():
    if os.environ.get("LLM_MODE", "stub") != "stub":
        raise ValueError("This helper is restricted to the lab stub.")
    if os.environ.get("LLM_STUB_URL", "http://llm:8000").rstrip("/") != "http://llm:8000":
        raise ValueError("Unexpected stub endpoint; inspect the configuration first.")


def require_normal_controls(connection):
    if connection.exists("mystery:faults", "mystery:at"):
        raise ValueError("Mystery incident state is present; end it through the lab procedure before capture.")
    if connection.smembers("faults") or connection.get("degradation_level") not in (None, "1"):
        raise ValueError("All faults must be OFF and level 1 restored before capture.")


def failed_records(connection, excluded_ids=()):
    """SCAN is not a transactional census; retain metadata only, deduplicated by ID."""
    records = {}
    for key in connection.scan_iter(match="complaint:*", count=500):
        complaint_id = key.removeprefix("complaint:")
        if not ID_PATTERN.fullmatch(complaint_id) or complaint_id in excluded_ids:
            continue
        status, received, due = connection.hmget(key, "status", "received_at", "due_at")
        if status == "triage_failed":
            if not valid_time(received) or not valid_time(due) or float(due) < float(received):
                raise ValueError(f"Invalid timestamps on {complaint_id}; investigate separately.")
            records[complaint_id] = {"received_at": received, "due_at": due,
                                     "remaining_ttl_ms": connection.pttl(key)}
    return records


def write_exclusive_json(path, document):
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w") as file:
        json.dump(document, file, indent=2)
        file.write("\n")


def capture_baseline(connection, output_path):
    """Record pre-existing failures before the operator enables a rehearsal fault."""
    require_normal_controls(connection)
    started = time.time()
    records = failed_records(connection)
    require_normal_controls(connection)
    finished = time.time()
    baseline = {"captured_at": finished, "llm_mode": "stub", "failed": records,
                "capture_started_at": started, "capture_finished_at": finished}
    write_exclusive_json(output_path, baseline)
    return {"baseline": str(output_path), "existing_failed_count": len(records),
            "sha256": fingerprint(baseline)}


def capture(connection, baseline_path, output_path):
    baseline = read_json(baseline_path)
    started = time.time()
    if (baseline.get("llm_mode") != "stub"
            or not isinstance(baseline.get("failed"), dict)
            or not valid_time(baseline.get("captured_at"))
            or float(baseline["captured_at"]) > started
            or any(not ID_PATTERN.fullmatch(item_id) for item_id in baseline["failed"])):
        raise ValueError("Invalid baseline file.")
    require_normal_controls(connection)
    records = failed_records(connection, excluded_ids=baseline["failed"])
    require_normal_controls(connection)
    payload = {"kind": KIND, "baseline_path": str(baseline_path),
               "baseline_sha256": fingerprint(baseline),
               "baseline_captured_at": baseline["captured_at"],
               "baseline_failed_ids": sorted(baseline["failed"]),
               "capture_started_at": started, "capture_finished_at": time.time(),
               "records": records}
    document = {"payload": payload, "sha256": fingerprint(payload)}
    write_exclusive_json(output_path, document)
    return {"manifest": str(output_path), "captured_failed_count": len(records),
            "example_ids": sorted(records)[:5], "sha256": document["sha256"]}


def load_manifest(path):
    document = read_json(path)
    payload = document["payload"]
    if payload.get("kind") != KIND or document.get("sha256") != fingerprint(payload):
        raise ValueError("Invalid or changed manifest.")
    baseline_time = payload.get("baseline_captured_at")
    start = payload.get("capture_started_at")
    finish = payload.get("capture_finished_at")
    if (not all(valid_time(v) for v in (baseline_time, start, finish))
            or not float(baseline_time) <= float(start) <= float(finish) <= time.time() + 5):
        raise ValueError("Invalid manifest times.")
    baseline_ids = set(payload["baseline_failed_ids"])
    for complaint_id, record in payload["records"].items():
        if (not ID_PATTERN.fullmatch(complaint_id) or complaint_id in baseline_ids
                or not valid_time(record.get("received_at"))
                or not valid_time(record.get("due_at"))
                or float(record["due_at"]) < float(record["received_at"])):
            raise ValueError("Invalid or baseline-ineligible manifest record.")
    return document


def selected_records(document, complaint_id=None):
    records = document["payload"]["records"]
    if complaint_id is not None:
        if complaint_id not in records:
            raise ValueError("That ID is not in this captured manifest.")
        return {complaint_id: records[complaint_id]}
    return dict(sorted(records.items()))


def replay(connection, document, complaint_id=None, batch_size=None, apply=False):
    if (complaint_id is None) == (batch_size is None):
        raise ValueError("Select one ID or a batch size.")
    if batch_size is not None and not 1 <= batch_size <= 20:
        raise ValueError("Batch size must be between 1 and 20.")
    results = {}
    selected = 0
    for item_id, record in selected_records(document, complaint_id).items():
        outcome = connection.eval(
            REPLAY_LUA, 6, f"complaint:{item_id}", "queue:triage", "faults", "degradation_level",
            "mystery:faults", "mystery:at",
            item_id, record["received_at"], record["due_at"], str(time.time()),
            str(MIN_TTL_MS), "apply" if apply else "preview", document["sha256"])
        results[item_id] = outcome
        if outcome in ("queued", "eligible"):
            selected += 1
            if selected >= (batch_size or 1):
                break
    return {"mode": "apply" if apply else "preview", "results": results,
            "counts": dict(Counter(results.values()))}


def inspect_status(connection, document, complaint_id=None):
    records = {}
    for item_id, original in selected_records(document, complaint_id).items():
        key = f"complaint:{item_id}"
        row = dict(zip(FIELDS, connection.hmget(key, *FIELDS)))
        row["remaining_ttl_ms"] = connection.pttl(key)
        row["timestamps_match_capture"] = all(
            row[field] == original[field] for field in ("received_at", "due_at"))
        if row["status"] is None:
            row["recovery_state"] = "missing_or_expired_unresolved"
        elif row["status"] == "triage_failed" and row["llm_recovery_queued_at"]:
            row["recovery_state"] = "replay_failed_needs_review"
        else:
            row["recovery_state"] = row["status"]
        records[item_id] = row
    return {"records": records,
            "counts": dict(Counter(row["recovery_state"] for row in records.values()))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    base = commands.add_parser("baseline", help="Capture failures already present before the fault")
    base.add_argument("--output", required=True)
    cap = commands.add_parser("capture")
    cap.add_argument("--baseline", required=True)
    cap.add_argument("--output", required=True)
    for command in ("replay", "status"):
        sub = commands.add_parser(command)
        sub.add_argument("--manifest", required=True)
        if command == "replay":
            selection = sub.add_mutually_exclusive_group(required=True)
            selection.add_argument("--id")
            selection.add_argument("--batch-size", type=int)
            sub.add_argument("--apply", action="store_true", help="Actually enqueue; otherwise preview only")
        else:
            sub.add_argument("--id")
    args = parser.parse_args()
    check_environment()
    import redis
    connection = redis.Redis(host=os.environ.get("REDIS_HOST", "redis"), port=6379,
                             decode_responses=True)
    if args.command == "baseline":
        result = capture_baseline(connection, args.output)
    elif args.command == "capture":
        result = capture(connection, args.baseline, args.output)
    else:
        document = load_manifest(args.manifest)
        if args.command == "status":
            result = inspect_status(connection, document, args.id)
        else:
            result = replay(connection, document, args.id, args.batch_size, args.apply)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError) as error:
        raise SystemExit(f"Stopped: {error}") from error
