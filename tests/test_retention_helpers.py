"""Isolated retention guard tests: temporary files and mocked GraphQL only."""

import copy
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import cleanup_raw_exports as cleanup
import phoenix_retention as phoenix


class RawExportTests(unittest.TestCase):
    NOW = 2_000_000_000

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        # macOS exposes /var through a symlink; fixtures use its canonical path.
        self.base = Path(self.tmp.name).resolve()
        self.root = self.base / "rehearsal-evidence/l02-upgrade/raw"
        self.root.mkdir(parents=True)
        (self.root / cleanup.MARKER).write_text(json.dumps(cleanup.MARKER_CONTENT))

    def file(self, name, age_days=8):
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("synthetic test data")
        timestamp = self.NOW - age_days * 86400
        os.utime(p, (timestamp, timestamp))
        return p

    def test_preview_does_not_remove_or_read_contents(self):
        old = self.file("old.json")
        plan = cleanup.run(self.root, now=self.NOW)
        self.assertEqual([x["path"] for x in plan["candidates"]], ["old.json"])
        self.assertTrue(old.exists())
        self.assertEqual(plan["removed"], [])
        self.assertNotIn("synthetic test data", json.dumps(plan))

    def test_apply_removes_only_expired_raw_regular_files(self):
        old = self.file("nested/old.json")
        recent = self.file("recent.json", 6)
        boundary = self.file("boundary.json", 7)
        reviewed = self.file("reviewed/hand-in.pdf")
        retained = self.root.parent / "reviewed"
        retained.mkdir()
        handin = retained / "final.pdf"
        handin.write_text("reviewed synthetic evidence")
        outside = self.base / "outside.json"
        outside.write_text("unrelated")
        (self.root / "file-link").symlink_to(outside)
        (self.root / "directory-link").symlink_to(retained, target_is_directory=True)
        plan = cleanup.run(self.root, now=self.NOW)
        result = cleanup.run(self.root, True, plan["plan_id"], self.NOW)
        self.assertEqual(result["removed"], ["nested/old.json"])
        self.assertFalse(old.exists())
        for path in (recent, boundary, reviewed, handin, outside, self.root / cleanup.MARKER):
            self.assertTrue(path.exists())

    def test_missing_or_changed_plan_refuses_deletion(self):
        old = self.file("old.json")
        with self.assertRaises(ValueError):
            cleanup.run(self.root, True, now=self.NOW)
        plan = cleanup.run(self.root, now=self.NOW)
        old.write_text("changed since preview")
        with self.assertRaises(ValueError):
            cleanup.run(self.root, True, plan["plan_id"], self.NOW)
        self.assertTrue(old.exists())

    def test_recheck_refuses_changed_candidate(self):
        old = self.file("old.json")
        plan = cleanup.run(self.root, now=self.NOW)
        old.write_text("new content")
        _, fd = cleanup.open_root(self.root)
        try:
            with self.assertRaises(ValueError):
                cleanup.delete_candidate(fd, plan["candidates"][0], self.NOW - cleanup.RETENTION_SECONDS)
        finally:
            os.close(fd)
        self.assertTrue(old.exists())

    def test_wrong_root_or_marker_is_rejected(self):
        with self.assertRaises(ValueError):
            cleanup.run(self.root.parent, now=self.NOW)
        (self.root / cleanup.MARKER).write_text('{"project":"another-project"}')
        with self.assertRaises(ValueError):
            cleanup.run(self.root, now=self.NOW)

    def test_symlink_root_is_rejected(self):
        target = self.base / "actual-raw"
        self.root.rename(target)
        self.root.symlink_to(target, target_is_directory=True)
        with self.assertRaises(ValueError):
            cleanup.run(self.root, now=self.NOW)

    def test_hardlinked_file_is_excluded(self):
        old = self.file("old.json")
        os.link(old, self.base / "reviewed-copy.json")
        plan = cleanup.run(self.root, now=self.NOW)
        self.assertEqual(plan["candidates"], [])

    def test_candidate_cannot_escape_or_name_reviewed_evidence(self):
        _, fd = cleanup.open_root(self.root)
        try:
            for name in ["/outside.json", "../outside.json", "reviewed/hand-in.pdf", cleanup.MARKER]:
                with self.assertRaises(ValueError):
                    cleanup.delete_candidate(fd, {"path": name}, self.NOW)
        finally:
            os.close(fd)

    def test_failure_after_one_deletion_reports_partial_receipt(self):
        first = self.file("a-old.json")
        second = self.file("b-old.json")
        plan = cleanup.run(self.root, now=self.NOW)
        original = cleanup.delete_candidate

        def guarded(fd, item, cutoff):
            if item["path"] == "b-old.json":
                raise OSError("synthetic permission failure")
            return original(fd, item, cutoff)

        with patch.object(cleanup, "delete_candidate", side_effect=guarded):
            result = cleanup.run(self.root, True, plan["plan_id"], self.NOW)
        self.assertEqual(result["mode"], "stopped")
        self.assertEqual(result["removed"], ["a-old.json"])
        self.assertEqual(result["failed_path"], "b-old.json")
        self.assertFalse(first.exists())
        self.assertTrue(second.exists())


class PhoenixPolicyTests(unittest.TestCase):
    ENDPOINT = "http://127.0.0.1:6007"

    def setUp(self):
        self.state = {
            "defaultProjectTraceRetentionPolicy": {
                "id": phoenix.DEFAULT_ID, "name": "Default", "cronExpression": "0 0 * * 0",
                "rule": {"__typename": "TraceRetentionRuleMaxDays", "maxDays": 0},
            },
            "projects": {"edges": [{"node": {"id": "Project:1", "name": "default",
                        "traceRetentionPolicy": {"id": phoenix.DEFAULT_ID}}}],
                        "pageInfo": {"hasNextPage": False}},
        }
        self.calls = []

    def request(self, endpoint, query, variables=None):
        self.calls.append((query, variables))
        if query == phoenix.MUTATION:
            data = variables["input"]
            self.assertNotIn("addProjects", data)
            self.state["defaultProjectTraceRetentionPolicy"]["cronExpression"] = data["cronExpression"]
            self.state["defaultProjectTraceRetentionPolicy"]["rule"] = {
                "__typename": "TraceRetentionRuleMaxDays", "maxDays": data["rule"]["maxDays"]["maxDays"]}
            return {}
        return copy.deepcopy(self.state)

    def test_preview_is_read_only(self):
        result = phoenix.run(self.ENDPOINT, request=self.request)
        self.assertEqual(result["mode"], "preview")
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(self.calls[0][0], phoenix.QUERY)

    def test_explicit_apply_verifies_policy(self):
        plan = phoenix.run(self.ENDPOINT, request=self.request)
        result = phoenix.run(self.ENDPOINT, True, plan["plan_id"], self.request)
        self.assertEqual(result["mode"], "applied")
        self.assertEqual(result["policy"]["cronExpression"], "0 * * * *")
        self.assertEqual(sum(q == phoenix.MUTATION for q, _ in self.calls), 1)

    def test_changed_plan_prevents_mutation(self):
        plan = phoenix.run(self.ENDPOINT, request=self.request)
        self.state["defaultProjectTraceRetentionPolicy"]["cronExpression"] = "0 1 * * *"
        with self.assertRaises(ValueError):
            phoenix.run(self.ENDPOINT, True, plan["plan_id"], self.request)
        self.assertFalse(any(q == phoenix.MUTATION for q, _ in self.calls))

    def test_unrelated_or_custom_projects_refused(self):
        for field, value in [("name", "another-project"), ("traceRetentionPolicy", {"id": "custom"})]:
            data = copy.deepcopy(self.state)
            data["projects"]["edges"][0]["node"][field] = value
            with self.assertRaises(ValueError):
                phoenix.preview(data, self.ENDPOINT)

    def test_partial_project_inventory_refused(self):
        self.state["projects"]["pageInfo"]["hasNextPage"] = True
        with self.assertRaises(ValueError):
            phoenix.preview(self.state, self.ENDPOINT)

    def test_endpoint_requires_loopback_and_does_not_allow_redirect_targets(self):
        for endpoint in ["https://example.com", "http://localhost:6007", "http://127.0.0.1:6007/path",
                         "http://user:pass@127.0.0.1:6007", "http://127.0.0.1"]:
            with self.assertRaises(ValueError):
                phoenix.endpoint_parts(endpoint)
        self.assertEqual(phoenix.endpoint_parts(self.ENDPOINT), ("127.0.0.1", 6007))

    def test_redirect_is_rejected_without_following_it(self):
        with patch.object(phoenix.http.client, "HTTPConnection") as connection:
            connection.return_value.getresponse.return_value.status = 302
            with self.assertRaises(ValueError):
                phoenix.graphql(self.ENDPOINT, phoenix.QUERY)
            self.assertEqual(connection.return_value.request.call_count, 1)
            connection.return_value.close.assert_called_once()

    def test_unverified_write_is_not_reported_as_success(self):
        plan = phoenix.run(self.ENDPOINT, request=self.request)

        def ignored_write(endpoint, query, variables=None):
            return {} if query == phoenix.MUTATION else copy.deepcopy(self.state)

        with self.assertRaisesRegex(ValueError, "not verified"):
            phoenix.run(self.ENDPOINT, True, plan["plan_id"], ignored_write)


if __name__ == "__main__":
    unittest.main(verbosity=2)
