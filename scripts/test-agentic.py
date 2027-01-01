"""Regression tests for imported delivery guards, links and Builder module discovery."""
import base64
from copy import deepcopy
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


prcheck = load("check-pr")
gopls = load("gopls-mcp")
docs = load("check-docs")


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        self.base, self.head = "a" * 64, "b" * 64
        self.pr = {"number": 2, "state": "open", "draft": False, "merged": False,
                   "mergeable": True, "mergeable_state": "clean",
                   "base": {"ref": "main", "sha": self.base, "repo": {"id": prcheck.REPOSITORY}},
                   "head": {"ref": "topic", "sha": self.head, "repo": {"id": prcheck.REPOSITORY}}}
        self.run = {"id": 10, "workflow_id": 30, "event": "pull_request", "path": prcheck.WORKFLOW_PATH,
                    "head_sha": self.head, "head_branch": "topic", "run_attempt": 1,
                    "repository": {"id": prcheck.REPOSITORY}, "head_repository": {"id": prcheck.REPOSITORY},
                    "pull_requests": [{"number": 2, "base": {"ref": "main", "sha": self.base},
                                       "head": {"sha": self.head}}],
                    "check_suite_id": 5, "html_url": "https://example.invalid/run/10",
                    "status": "completed", "conclusion": "success"}
        self.job = {"id": 20, "head_sha": self.head, "name": prcheck.JOB, "run_id": 10,
                    "run_attempt": 1, "check_run_url": "https://example.invalid/check/8",
                    "status": "completed", "conclusion": "success",
                    "steps": [{"name": name, "status": "completed", "conclusion": "success"}
                              for name in prcheck.STEPS]}
        self.check = {"id": 8, "name": prcheck.JOB, "url": self.job["check_run_url"],
                      "head_sha": self.head, "app": {"id": prcheck.APP, "slug": "github-actions"},
                      "check_suite": {"id": 5}, "details_url": "https://example.invalid/run/10/job/20",
                      "status": "completed", "conclusion": "success"}

    def verify(self):
        prcheck.verify_ci(self.pr, self.run, [self.check], {"total_count": 1, "jobs": [self.job]}, 30)

    def test_exact_revision_ci_passes(self):
        prcheck.verify_pr(self.pr, 2, self.base, self.head)
        self.verify()

    def test_wrong_repository_is_rejected(self):
        self.pr["head"]["repo"]["id"] = 1514228696
        with self.assertRaises(ValueError):
            prcheck.verify_pr(self.pr, 2, self.base, self.head)

    def test_changed_head_is_rejected(self):
        with self.assertRaises(ValueError):
            prcheck.verify_pr(self.pr, 2, self.base, "c" * 64)

    def test_stale_base_is_rejected(self):
        self.run["pull_requests"][0]["base"]["sha"] = "c" * 64
        with self.assertRaises(ValueError):
            self.verify()

    def test_skipped_step_is_rejected(self):
        self.job["steps"][-1]["conclusion"] = "skipped"
        with self.assertRaises(ValueError):
            self.verify()

    def test_old_attempt_is_rejected(self):
        self.job["run_attempt"] = 2
        with self.assertRaises(ValueError):
            self.verify()

    def test_wrong_workflow_is_rejected(self):
        self.run["workflow_id"] = 471318349
        with self.assertRaises(ValueError):
            self.verify()

    def test_duplicate_check_is_rejected(self):
        with self.assertRaises(ValueError):
            prcheck.verify_ci(self.pr, self.run, [self.check, self.check],
                              {"total_count": 1, "jobs": [self.job]}, 30)

    def test_latest_failure_cannot_fall_back_to_success(self):
        older = dict(self.run, run_number=1)
        newer = dict(self.run, id=11, run_number=2, conclusion="failure")
        with patch.object(prcheck, "history", return_value=[older, newer]):
            self.assertEqual(prcheck.current_run(self.pr)["id"], 11)
        self.run = newer
        with self.assertRaises(ValueError):
            self.verify()

    def test_incomplete_history_is_rejected(self):
        with patch.object(prcheck, "api", return_value=[{"total_count": 2, "jobs": [{"id": 1}]}]):
            with self.assertRaises(ValueError):
                prcheck.history("irrelevant", "jobs")

    def test_workflow_digest_matches_exact_bytes(self):
        content = (ROOT / prcheck.WORKFLOW_PATH).read_bytes()
        prcheck.verify_workflow({"type": "file", "encoding": "base64",
                                 "content": base64.b64encode(content).decode()})
        with self.assertRaises(ValueError):
            prcheck.verify_workflow({"type": "file", "encoding": "base64",
                                     "content": base64.b64encode(content+b"\n").decode()})

    def test_branch_protection_is_not_optional(self):
        rules = {"required_status_checks": {"strict": True, "checks": [{"context": prcheck.JOB, "app_id": prcheck.APP}]},
                 "required_pull_request_reviews": {"required_approving_review_count": 1,
                                                   "dismiss_stale_reviews": True,
                                                   "bypass_pull_request_allowances": {"users": [], "teams": [], "apps": []}},
                 "enforce_admins": {"enabled": True},
                 "allow_force_pushes": {"enabled": False}, "allow_deletions": {"enabled": False}}
        prcheck.verify_protection(rules)
        for key in ("allow_force_pushes", "allow_deletions", "enforce_admins"):
            changed = deepcopy(rules)
            changed[key]["enabled"] = not changed[key]["enabled"]
            with self.subTest(key=key), self.assertRaises(ValueError):
                prcheck.verify_protection(changed)
        for key, value in (("required_approving_review_count", 0), ("dismiss_stale_reviews", False)):
            changed = deepcopy(rules)
            changed["required_pull_request_reviews"][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                prcheck.verify_protection(changed)

    def test_review_requires_approval_and_resolved_threads(self):
        review = {"reviewDecision": "APPROVED"}
        threads = {"totalCount": 1, "nodes": [{"isResolved": True}]}
        prcheck.verify_review(review, threads)
        for changed_review, changed_threads in (
                ({"reviewDecision": None}, threads),
                ({"reviewDecision": "REVIEW_REQUIRED"}, threads),
                (review, {"totalCount": 1, "nodes": [{"isResolved": False}]}),
                (review, {"totalCount": 2, "nodes": [{"isResolved": True}]})):
            with self.subTest(review=changed_review, threads=changed_threads), self.assertRaises(ValueError):
                prcheck.verify_review(changed_review, changed_threads)


class ModuleTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="builder module ")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True, capture_output=True)

    def add_module(self, name):
        directory = self.root / name
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "go.mod").write_text("module example.invalid/synthetic\n\ngo 1.23\n")
        subprocess.run(["git", "-C", str(self.root), "add", "."], check=True, capture_output=True)
        return directory

    def test_no_module_fails_clearly(self):
        with self.assertRaisesRegex(ValueError, "No unique tracked Go module"):
            gopls.module_root(self.root)

    def test_one_nested_module_is_discovered(self):
        module = self.add_module("modules/build")
        self.assertEqual(gopls.module_root(self.root), module)

    def test_root_module_is_discovered(self):
        self.add_module(".")
        self.assertEqual(gopls.module_root(self.root), self.root)

    def test_multiple_modules_require_selection(self):
        first = self.add_module("one")
        self.add_module("two")
        with self.assertRaises(ValueError):
            gopls.module_root(self.root)
        self.assertEqual(gopls.module_root(self.root, "one"), first)

    def test_selection_outside_checkout_is_rejected(self):
        self.add_module("one")
        with self.assertRaises(ValueError):
            gopls.module_root(self.root, "..")

    def test_symlink_module_is_rejected(self):
        (self.root / "target").write_text("module example.invalid/synthetic\n")
        (self.root / "go.mod").symlink_to("target")
        subprocess.run(["git", "-C", str(self.root), "add", "."], check=True, capture_output=True)
        with self.assertRaises(ValueError):
            gopls.module_root(self.root)


class LinkTests(unittest.TestCase):
    def test_existing_heading_passes_and_missing_heading_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, target = Path(tmp) / "a.md", Path(tmp) / "b.md"
            target.write_text("# Target\n")
            source.write_text("[target](b.md#target)\n")
            docs.check_links({source.resolve(), target.resolve()})
            source.write_text("[target](b.md#absent)\n")
            with self.assertRaises(SystemExit):
                docs.check_links({source.resolve(), target.resolve()})

    def test_missing_file_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "a.md"
            source.write_text("[missing](missing.md)\n")
            with self.assertRaises(SystemExit):
                docs.check_links({source.resolve()})


if __name__ == "__main__":
    unittest.main(verbosity=2)
