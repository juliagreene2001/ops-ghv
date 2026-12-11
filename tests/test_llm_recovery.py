"""Independent, isolated helper tests. Never connects to a Redis server."""

import copy
import importlib.metadata
import importlib.util
import json
import os
import stat
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

import fakeredis

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("llm_recovery", HERE.parent / "scripts" / "llm_recovery.py")
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.server = fakeredis.FakeServer(version=(8, 0))
        self.redis = fakeredis.FakeRedis(server=self.server, decode_responses=True)
        self.cid = "a" * 32
        self.key = "complaint:" + self.cid
        self.received = str(time.time() - 60)
        self.due = str(float(self.received) + 900)
        self.redis.hset(self.key, mapping={
            "status": "triage_failed", "received_at": self.received,
            "due_at": self.due, "narrative": "PRIVATE_NARRATIVE_TEST_SENTINEL",
            "customer_ref": "PRIVATE_CUSTOMER_TEST_SENTINEL",
        })
        self.redis.pexpire(self.key, 3600000)
        now = time.time()
        payload = {
            "kind": helper.KIND, "baseline_path": "baseline.json",
            "baseline_sha256": "0" * 64, "baseline_captured_at": now - 600,
            "baseline_failed_ids": [], "capture_started_at": now - 20,
            "capture_finished_at": now - 10,
            "records": {self.cid: {"received_at": self.received, "due_at": self.due,
                                   "remaining_ttl_ms": 3600000}},
        }
        self.document = {"payload": payload, "sha256": helper.fingerprint(payload)}

    def values(self):
        result = {}
        for key in sorted(self.redis.scan_iter()):
            kind = self.redis.type(key)
            if kind == "hash":
                value = self.redis.hgetall(key)
            elif kind == "list":
                value = self.redis.lrange(key, 0, -1)
            elif kind == "set":
                value = sorted(self.redis.smembers(key))
            elif kind == "string":
                value = self.redis.get(key)
            else:
                raise AssertionError(kind)
            result[key] = (kind, value)
        return result

    def replay(self, apply=True):
        return helper.replay(self.redis, self.document, complaint_id=self.cid, apply=apply)

    def result(self, result):
        return result["results"][self.cid]

    def test_first_success_preserves_deadline_and_exact_expiry(self):
        expiry = self.redis.pexpiretime(self.key)
        original = self.redis.hgetall(self.key)
        self.assertEqual(self.result(self.replay()), "queued")
        self.assertEqual(self.redis.lrange("queue:triage", 0, -1), [self.cid])
        changed = self.redis.hgetall(self.key)
        self.assertEqual(changed["status"], "recovery_queued")
        self.assertGreater(float(changed["llm_recovery_queued_at"]), 0)
        self.assertEqual(changed["llm_recovery_manifest"], self.document["sha256"])
        for key, value in original.items():
            if key != "status":
                self.assertEqual(changed[key], value)
        self.assertEqual(self.redis.pexpiretime(self.key), expiry)

    def test_repeat_and_refailure_never_reenqueue(self):
        self.assertEqual(self.result(self.replay()), "queued")
        self.assertEqual(self.result(self.replay()), "already_attempted")
        self.assertEqual(self.redis.lpop("queue:triage"), self.cid)
        self.redis.hset(self.key, "status", "triage_failed")
        self.assertEqual(self.result(self.replay()), "already_attempted")
        self.assertEqual(self.redis.llen("queue:triage"), 0)
        status = helper.inspect_status(self.redis, self.document)
        self.assertEqual(status["records"][self.cid]["recovery_state"], "replay_failed_needs_review")

    def test_concurrent_calls_enqueue_once(self):
        def replay(_):
            conn = fakeredis.FakeRedis(server=self.server, decode_responses=True)
            return helper.replay(conn, self.document, complaint_id=self.cid, apply=True)["results"][self.cid]
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(replay, range(16)))
        self.assertEqual(results.count("queued"), 1)
        self.assertEqual(results.count("already_attempted"), 15)
        self.assertEqual(self.redis.lrange("queue:triage", 0, -1), [self.cid])

    def test_preview_is_read_only_including_expiry(self):
        before, expiry = self.values(), self.redis.pexpiretime(self.key)
        self.assertEqual(self.result(self.replay(apply=False)), "eligible")
        self.assertEqual(self.values(), before)
        self.assertEqual(self.redis.pexpiretime(self.key), expiry)

    def test_mystery_blocks_preview_and_apply_but_allows_read_only_status(self):
        cases = (
            ("scheduled", lambda r: (r.sadd("mystery:faults", "HIDDEN_SCENARIO_TEST_SENTINEL"),
                                    r.set("mystery:at", time.time() + 120))),
            ("active", lambda r: (r.sadd("mystery:faults", "HIDDEN_SCENARIO_TEST_SENTINEL"),
                                 r.set("mystery:at", time.time() - 120))),
            ("faults_only", lambda r: r.sadd("mystery:faults", "HIDDEN_SCENARIO_TEST_SENTINEL")),
            ("time_only", lambda r: r.set("mystery:at", "")),
            ("unexpected_type", lambda r: r.hset("mystery:faults", "hidden", "value")),
        )
        for name, configure in cases:
            with self.subTest(state=name):
                self.setUp()
                configure(self.redis)
                before, expiry = self.values(), self.redis.pexpiretime(self.key)
                for apply in (False, True):
                    result = self.replay(apply=apply)
                    self.assertEqual(self.result(result), "mystery_present")
                    self.assertNotIn("HIDDEN_SCENARIO", json.dumps(result))
                    self.assertEqual(self.values(), before)
                    self.assertEqual(self.redis.pexpiretime(self.key), expiry)
                status = helper.inspect_status(self.redis, self.document)
                self.assertEqual(status["counts"], {"triage_failed": 1})
                self.assertNotIn("HIDDEN_SCENARIO", json.dumps(status))
                self.assertEqual(self.values(), before)
                self.assertEqual(self.redis.pexpiretime(self.key), expiry)

    def test_mystery_scheduled_after_preview_blocks_apply(self):
        self.assertEqual(self.result(self.replay(apply=False)), "eligible")
        self.redis.sadd("mystery:faults", "HIDDEN_SCENARIO_TEST_SENTINEL")
        self.redis.set("mystery:at", time.time() + 120)
        before, expiry = self.values(), self.redis.pexpiretime(self.key)
        self.assertEqual(self.result(self.replay(apply=True)), "mystery_present")
        self.assertEqual(self.values(), before)
        self.assertEqual(self.redis.pexpiretime(self.key), expiry)
        self.assertFalse(self.redis.hexists(self.key, "llm_recovery_queued_at"))
        self.assertEqual(self.redis.llen("queue:triage"), 0)

    def test_rejections_do_not_write(self):
        cases = [
            ("fault_active", lambda r: r.sadd("faults", "llm-overloaded")),
            ("invalid_faults_key", lambda r: r.set("faults", "oops")),
            ("not_level_1", lambda r: r.set("degradation_level", "3")),
            ("invalid_level_key", lambda r: r.sadd("degradation_level", "1")),
            ("missing", lambda r: r.delete(self.key)),
            ("invalid_record_type", lambda r: (r.delete(self.key), r.set(self.key, "oops"))),
            ("invalid_queue_type", lambda r: r.set("queue:triage", "oops")),
            ("invalid_timestamps", lambda r: r.hdel(self.key, "due_at")),
            ("invalid_timestamps", lambda r: r.hset(self.key, "due_at", "bad")),
            ("invalid_timestamps", lambda r: r.hset(self.key, "due_at", str(float(self.received) - 1))),
            ("timestamps_changed", lambda r: r.hset(self.key, "received_at", str(float(self.received) - 1))),
            ("already_attempted", lambda r: r.hset(self.key, "llm_recovery_queued_at", "")),
            ("not_failed", lambda r: r.hset(self.key, "status", "answered")),
            ("insufficient_retention", lambda r: r.pexpire(self.key, helper.MIN_TTL_MS - 1000)),
            ("insufficient_retention", lambda r: r.persist(self.key)),
            ("already_in_queue", lambda r: r.rpush("queue:triage", self.cid)),
        ]
        for expected, mutate in cases:
            with self.subTest(expected=expected):
                self.setUp()
                mutate(self.redis)
                before = self.values()
                expiry = self.redis.pexpiretime(self.key)
                self.assertEqual(self.result(self.replay()), expected)
                self.assertEqual(self.values(), before)
                self.assertEqual(self.redis.pexpiretime(self.key), expiry)

    def test_manifest_validation_and_selection(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "manifest.json"
            def save(doc):
                path.write_text(json.dumps(doc))
            save(self.document)
            self.assertEqual(helper.load_manifest(path), self.document)
            before = self.values()
            with self.assertRaises(ValueError):
                helper.replay(self.redis, self.document, complaint_id="b" * 32, apply=True)
            self.assertEqual(self.values(), before)
            changed = copy.deepcopy(self.document)
            changed["payload"]["records"][self.cid]["due_at"] = "1"
            save(changed)
            with self.assertRaises(ValueError):
                helper.load_manifest(path)
            for alteration in ("baseline", "bad_id", "nonfinite", "future"):
                doc = copy.deepcopy(self.document)
                payload = doc["payload"]
                if alteration == "baseline":
                    payload["baseline_failed_ids"] = [self.cid]
                elif alteration == "bad_id":
                    payload["records"]["not-a-uuid"] = payload["records"].pop(self.cid)
                elif alteration == "nonfinite":
                    payload["records"][self.cid]["received_at"] = "nan"
                else:
                    payload["capture_finished_at"] = time.time() + 100
                doc["sha256"] = helper.fingerprint(payload)
                save(doc)
                with self.subTest(alteration=alteration), self.assertRaises(ValueError):
                    helper.load_manifest(path)

    def test_batch_cap_and_required_selection(self):
        for kwargs in ({}, {"batch_size": 0}, {"batch_size": 21},
                       {"batch_size": 1, "complaint_id": self.cid}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                helper.replay(self.redis, self.document, apply=True, **kwargs)
        self.assertEqual(helper.replay(self.redis, self.document, batch_size=1)["counts"], {"eligible": 1})

    def test_status_missing_unresolved_and_no_private_fields(self):
        before, expiry = self.values(), self.redis.pexpiretime(self.key)
        result = helper.inspect_status(self.redis, self.document)
        self.assertEqual(self.values(), before)
        self.assertEqual(self.redis.pexpiretime(self.key), expiry)
        self.assertNotIn("PRIVATE_", json.dumps(result))
        self.assertEqual(result["records"][self.cid]["recovery_state"], "triage_failed")
        self.redis.delete(self.key)
        row = helper.inspect_status(self.redis, self.document)["records"][self.cid]
        self.assertEqual(row["recovery_state"], "missing_or_expired_unresolved")
        self.assertEqual(row["remaining_ttl_ms"], -2)
        self.assertFalse(row["timestamps_match_capture"])

    def test_status_answered_preserves_late_outcome(self):
        self.redis.hset(self.key, mapping={"status": "answered", "answered_at": str(time.time()),
                                           "within_deadline": "no", "team": "cards"})
        row = helper.inspect_status(self.redis, self.document)["records"][self.cid]
        self.assertEqual(row["recovery_state"], "answered")
        self.assertEqual(row["within_deadline"], "no")
        self.assertTrue(row["timestamps_match_capture"])

    def test_baseline_capture_roundtrip_is_metadata_only_and_deduplicated(self):
        with tempfile.TemporaryDirectory() as folder:
            baseline_path = Path(folder) / "baseline.json"
            manifest_path = Path(folder) / "manifest.json"
            before, expiry = self.values(), self.redis.pexpiretime(self.key)
            with patch.object(self.redis, "hmget", wraps=self.redis.hmget) as reads:
                result = helper.capture_baseline(self.redis, baseline_path)
            self.assertEqual(result["existing_failed_count"], 1)
            self.assertEqual(self.values(), before)
            self.assertEqual(self.redis.pexpiretime(self.key), expiry)
            self.assertEqual(reads.call_args.args[1:], ("status", "received_at", "due_at"))
            baseline = json.loads(baseline_path.read_text())
            self.assertEqual(set(baseline["failed"]), {self.cid})
            self.assertNotIn("PRIVATE_", baseline_path.read_text())
            self.assertLessEqual(baseline["capture_started_at"], baseline["captured_at"])
            self.assertEqual(stat.S_IMODE(baseline_path.stat().st_mode), 0o600)

            new_id = "b" * 32
            new_key = "complaint:" + new_id
            self.redis.hset(new_key, mapping=self.redis.hgetall(self.key))
            self.redis.pexpire(new_key, 3600000)
            before = self.values()
            # SCAN may repeat keys; metadata is keyed by ID and baseline IDs are excluded.
            with patch.object(self.redis, "scan_iter", return_value=iter(
                    [self.key, new_key, new_key, "complaint:not-an-id"])), \
                    patch.object(self.redis, "hmget", wraps=self.redis.hmget) as reads:
                result = helper.capture(self.redis, baseline_path, manifest_path)
            self.assertEqual(result["captured_failed_count"], 1)
            self.assertEqual(self.values(), before)
            for call in reads.call_args_list:
                self.assertEqual(call.args[1:], ("status", "received_at", "due_at"))
                self.assertEqual(call.args[0], new_key)
            document = helper.load_manifest(manifest_path)
            self.assertEqual(set(document["payload"]["records"]), {new_id})
            self.assertEqual(document["payload"]["baseline_sha256"], helper.fingerprint(baseline))
            self.assertNotIn("PRIVATE_", manifest_path.read_text())
            self.assertEqual(stat.S_IMODE(manifest_path.stat().st_mode), 0o600)
            original_files = (baseline_path.read_bytes(), manifest_path.read_bytes())
            with self.assertRaises(FileExistsError):
                helper.capture_baseline(self.redis, baseline_path)
            with self.assertRaises(FileExistsError):
                helper.capture(self.redis, baseline_path, manifest_path)
            self.assertEqual((baseline_path.read_bytes(), manifest_path.read_bytes()), original_files)

    def test_capture_accepts_historic_baseline_and_rejects_bad_baselines(self):
        with tempfile.TemporaryDirectory() as folder:
            baseline_path = Path(folder) / "baseline.json"
            manifest_path = Path(folder) / "manifest.json"
            historic = {"captured_at": time.time() - 600, "llm_mode": "stub", "failed": {}}
            baseline_path.write_text(json.dumps(historic))
            helper.capture(self.redis, baseline_path, manifest_path)
            self.assertIn(self.cid, helper.load_manifest(manifest_path)["payload"]["records"])
            manifest_path.unlink()
            for change in ({"llm_mode": "openai"}, {"captured_at": "nan"},
                           {"captured_at": time.time() + 100}, {"failed": []},
                           {"failed": {"bad-id": {}}}):
                baseline_path.write_text(json.dumps(historic | change))
                before = self.values()
                with self.subTest(change=change), self.assertRaises(ValueError):
                    helper.capture(self.redis, baseline_path, manifest_path)
                self.assertFalse(manifest_path.exists())
                self.assertEqual(self.values(), before)

    def test_baseline_and_capture_require_normal_controls_and_valid_timestamps(self):
        with tempfile.TemporaryDirectory() as folder:
            baseline_path = Path(folder) / "baseline.json"
            baseline_path.write_text(json.dumps({
                "captured_at": time.time() - 600, "llm_mode": "stub", "failed": {}}))
            for mutate in (lambda r: r.sadd("faults", "triage-v2"),
                           lambda r: r.set("degradation_level", "2"),
                           lambda r: r.hset(self.key, "due_at", "nan")):
                self.setUp()
                mutate(self.redis)
                before, expiry = self.values(), self.redis.pexpiretime(self.key)
                output_path = Path(folder) / "output.json"
                with self.assertRaises(ValueError):
                    helper.capture_baseline(self.redis, output_path)
                with self.assertRaises(ValueError):
                    helper.capture(self.redis, baseline_path, output_path)
                self.assertFalse(output_path.exists())
                self.assertEqual(self.values(), before)
                self.assertEqual(self.redis.pexpiretime(self.key), expiry)

    def test_mystery_blocks_baseline_and_capture_before_scan(self):
        with tempfile.TemporaryDirectory() as folder:
            baseline_path = Path(folder) / "baseline.json"
            baseline_path.write_text(json.dumps({
                "captured_at": time.time() - 600, "llm_mode": "stub", "failed": {}}))
            output_path = Path(folder) / "output.json"
            for offset in (-120, 120):
                self.setUp()
                self.redis.sadd("mystery:faults", "HIDDEN_SCENARIO_TEST_SENTINEL")
                self.redis.set("mystery:at", time.time() + offset)
                before, expiry = self.values(), self.redis.pexpiretime(self.key)
                for operation in (lambda: helper.capture_baseline(self.redis, output_path),
                                  lambda: helper.capture(self.redis, baseline_path, output_path)):
                    with self.subTest(offset=offset), patch.object(helper, "failed_records") as scan:
                        with self.assertRaisesRegex(ValueError, "Mystery incident state") as error:
                            operation()
                        scan.assert_not_called()
                    self.assertNotIn("HIDDEN_SCENARIO", str(error.exception))
                    self.assertFalse(output_path.exists())
                    self.assertEqual(self.values(), before)
                    self.assertEqual(self.redis.pexpiretime(self.key), expiry)

    def test_mystery_appearing_during_scan_blocks_file_creation(self):
        with tempfile.TemporaryDirectory() as folder:
            baseline_path = Path(folder) / "baseline.json"
            baseline_path.write_text(json.dumps({
                "captured_at": time.time() - 600, "llm_mode": "stub", "failed": {}}))
            output_path = Path(folder) / "output.json"
            for offset in (-120, 120):
                for command in ("baseline", "capture"):
                    self.setUp()
                    original_read = self.redis.hmget
                    expiry = self.redis.pexpiretime(self.key)
                    expected = {}

                    def read_and_start_mystery(*args, **kwargs):
                        result = original_read(*args, **kwargs)
                        # The fixture simulates an operator changing controls mid-scan.
                        self.redis.sadd("mystery:faults", "HIDDEN_SCENARIO_TEST_SENTINEL")
                        self.redis.set("mystery:at", time.time() + offset)
                        expected.update(self.values())
                        return result

                    with self.subTest(offset=offset, command=command), \
                            patch.object(self.redis, "hmget", side_effect=read_and_start_mystery):
                        with self.assertRaisesRegex(ValueError, "Mystery incident state") as error:
                            if command == "baseline":
                                helper.capture_baseline(self.redis, output_path)
                            else:
                                helper.capture(self.redis, baseline_path, output_path)
                    self.assertNotIn("HIDDEN_SCENARIO", str(error.exception))
                    self.assertFalse(output_path.exists())
                    self.assertEqual(self.values(), expected)
                    self.assertEqual(self.redis.pexpiretime(self.key), expiry)

    def test_stub_environment_guard(self):
        with patch.dict(os.environ, {}, clear=True):
            helper.check_environment()
        with patch.dict(os.environ, {"LLM_MODE": "stub", "LLM_STUB_URL": "http://llm:8000/"}, clear=True):
            helper.check_environment()
        for environment in ({"LLM_MODE": "openai"},
                            {"LLM_MODE": "stub", "LLM_STUB_URL": "https://example.invalid"}):
            with self.subTest(environment=environment), patch.dict(os.environ, environment, clear=True):
                with self.assertRaises(ValueError):
                    helper.check_environment()


if __name__ == "__main__":
    for package in ("fakeredis", "lupa", "redis", "sortedcontainers"):
        print(f"{package}=={importlib.metadata.version(package)}", flush=True)
    unittest.main(verbosity=2)
