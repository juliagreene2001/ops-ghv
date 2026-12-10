import contextlib
import io
import json
import threading
import time
from datetime import datetime, timezone

import httpx
from lab import audit, batch
from lab.common import REDIS
from lab.data import AUDIT_FEATURE_FORMAT, AUDIT_ONLY_FEATURES, MODEL_FEATURES, load_rows, model_inputs, to_answers

def now():
    return datetime.now(timezone.utc).isoformat()

result = {"started_at": now(), "checks": {}, "levels": [], "applications": []}
def check(name, condition):
    result["checks"][name] = bool(condition)
    if not condition:
        raise AssertionError(name)

watchdog_stop = threading.Event()
def watchdog():
    if not watchdog_stop.wait(60):
        REDIS.set("degradation_level", 1)
        result["watchdog_triggered"] = True

try:
    check("fresh_faults_off_level1", not REDIS.smembers("faults") and int(REDIS.get("degradation_level") or 1) == 1)
    check("empty_starting_book", REDIS.llen("book") == 0)
    rows = load_rows()
    with httpx.Client(timeout=10) as http, audit.connect() as conn:
        check("empty_starting_audit", conn.execute("SELECT count(*) FROM decisions").fetchone()[0] == 0)
        valid = to_answers(rows[0])
        malformed = {**valid, "age": 12}
        del malformed["savings"]
        bad = http.post("http://gateway:8000/applications", json={"applicant_ref": "A70000000", "form_version": "2026.11", "answers": malformed})
        check("gateway_rejects_bad_age_and_missing_savings", bad.status_code == 422 and {"age", "savings"}.issubset({e["loc"][-1] for e in bad.json()["detail"]}))
        for level, name in [(1, "gbm"), (3, "scorecard")]:
            REDIS.set("degradation_level", level)
            if level == 3:
                threading.Thread(target=watchdog, daemon=True).start()
            time.sleep(1.3)
            expected = name + "-2026.11.1-no-sensitive"
            all_inputs = [model_inputs(row) for row in rows]
            scored = http.post("http://scorer:8000/score_batch", json={"rows": all_inputs})
            check(f"{name}_batch_model_version", scored.status_code == 200 and scored.json()["model_version"] == expected)
            probabilities = scored.json()["p_good"]
            selected = [max(range(len(rows)), key=probabilities.__getitem__), min(range(len(rows)), key=probabilities.__getitem__)]
            for path, wrapper in [("score", "features"), ("score_batch", "rows")]:
                for kind in ("extra", "missing"):
                    invalid = dict(all_inputs[0])
                    if kind == "extra":
                        invalid["age"] = rows[0]["age"]
                    else:
                        del invalid[MODEL_FEATURES[0]]
                    payload = {wrapper: [invalid] if wrapper == "rows" else invalid}
                    rejected = http.post("http://scorer:8000/" + path, json=payload)
                    check(f"{name}_{path}_rejects_{kind}_field", rejected.status_code == 422)
            decisions = []
            for case, row_index in enumerate(selected):
                source = dict(rows[row_index])
                alternate = {**source, "age": 99 if source["age"] != 99 else 18,
                             "personal_status_sex": 1 if source["personal_status_sex"] != 1 else 4,
                             "foreign_worker": 1 if source["foreign_worker"] != 1 else 2}
                pair = []
                for row in (source, alternate):
                    ref = f"A{70000001 + len(result['applications']):08d}"
                    response = http.post("http://gateway:8000/applications", json={"applicant_ref": ref, "form_version": "2026.11", "answers": to_answers(row)})
                    check(f"application_{len(result['applications'])}_accepted", response.status_code == 202)
                    app_id = response.json()["id"]
                    deadline = time.monotonic() + 15
                    while True:
                        state = http.get("http://gateway:8000/applications/" + app_id).raise_for_status().json()
                        if state["status"] != "queued" or time.monotonic() >= deadline:
                            break
                        time.sleep(.15)
                    check(f"{app_id}_decided", state["status"] == "decided")
                    record = audit._decision(conn, app_id)
                    check(f"{app_id}_model_version", record["model_version"] == expected)
                    features = record["features"]
                    check(f"{app_id}_feature_separation", features["format"] == AUDIT_FEATURE_FORMAT and set(features["model_inputs"]) == set(MODEL_FEATURES) and set(features["audit_only"]) == set(AUDIT_ONLY_FEATURES) and features["model_inputs"] == model_inputs(row) and features["audit_only"] == {f: row[f] for f in AUDIT_ONLY_FEATURES})
                    result["applications"].append({"app_id": app_id, "level": level, "case": case, "model_version": record["model_version"], "decision": record["decision"], "p_good": record["p_good"], "reason_count": len(record["reasons"]), "recorded_at": record["recorded_at"]})
                    pair.append(record)
                check(f"{name}_case{case}_audit_change_scoring_invariant", all(pair[0][key] == pair[1][key] for key in ("p_good", "decision", "model_version", "reasons")) and pair[0]["features"]["audit_only"] != pair[1]["features"]["audit_only"])
                decisions.append(pair[0]["decision"])
                if case == 1:
                    check(f"{name}_nonapproval_has_reasons", pair[0]["decision"] != "approve" and bool(pair[0]["reasons"]))
            check(f"{name}_approved_and_nonapproved_cases", decisions[0] == "approve" and decisions[1] != "approve")
            book = [json.loads(v) for v in REDIS.lrange("book", 0, -1)]
            check(f"{name}_nonempty_book_17_inputs", len(book) >= 2 and all(set(v) == set(MODEL_FEATURES) for v in book))
            before_rows = batch.ROWS._value.get()
            before_success = batch.RUNS.labels("success")._value.get()
            batch.run_once(http)
            check(f"{name}_batch_rescores_whole_book", batch.ROWS._value.get() - before_rows == len(book) and batch.RUNS.labels("success")._value.get() - before_success == 1)
            result["levels"].append({"level": level, "model_version": expected, "book_entries": len(book), "observed_at": now()})
        REDIS.set("degradation_level", 1)
        watchdog_stop.set()
        time.sleep(1.3)
        resumed = http.post("http://scorer:8000/score", json={"features": model_inputs(rows[0])}).raise_for_status().json()
        check("restored_gbm", resumed["model_version"] == "gbm-2026.11.1-no-sensitive")
        captured = io.StringIO()
        with contextlib.redirect_stdout(captured):
            intact = audit.verify(conn)
            audit.head(conn)
            audit.show(conn, result["applications"][0]["app_id"])
        result["audit_output"] = captured.getvalue()
        check("postgres_chain_intact", intact)
        check("audit_reader_shows_both_groups", "audit only (excluded from scoring)" in captured.getvalue() and "model inputs" in captured.getvalue() and "matches what was recorded" in captured.getvalue())
        check("all_eight_audit_rows_present", conn.execute("SELECT count(*) FROM decisions").fetchone()[0] == 8)
        check("final_queue_empty_faults_off", REDIS.llen("queue:decisions") == 0 and not REDIS.smembers("faults"))
    result["passed"] = True
except Exception as error:
    result["passed"] = False
    result["error"] = repr(error)
finally:
    REDIS.set("degradation_level", 1)
    watchdog_stop.set()
    result["finished_at"] = now()
    result["final_level"] = int(REDIS.get("degradation_level"))
    print(json.dumps(result, indent=2))
raise SystemExit(0 if result["passed"] else 1)
