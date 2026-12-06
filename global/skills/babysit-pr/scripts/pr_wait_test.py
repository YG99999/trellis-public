import contextlib
import io
import tempfile
import time
import unittest
from datetime import datetime, timezone
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path
from unittest import mock

path = Path(__file__).with_name("pr-wait")
loader = SourceFileLoader("pr_wait", str(path))
pr_wait = module_from_spec(spec_from_loader("pr_wait", loader))
loader.exec_module(pr_wait)

HEAD = "b" * 40
OLD = "a" * 40
NOTE = "> [!NOTE]\n> 🤖 **Claude Opus 5.5 responding on behalf of owner**\n\n"


def iso(seconds_ago: float) -> str:
    return datetime.fromtimestamp(time.time() - seconds_ago, timezone.utc).isoformat().replace("+00:00", "Z")


def codex_summary(sha: str, status: str) -> dict:
    marker = '{"code_review":{"commit_sha":"%s","status":"%s"}}' % (sha, status)
    return {"id": "s", "url": "u", "createdAt": iso(3600), "body": f"<!-- codex-review-state:v1 {marker} -->",
            "author": {"login": "chatgpt-codex-connector", "__typename": "Bot"}}


def ask(seconds_ago: float) -> dict:
    return {"id": f"ask{seconds_ago}", "url": "u", "createdAt": iso(seconds_ago), "body": NOTE + "@codex review",
            "author": {"login": "owner", "__typename": "User"}}


class CodexAsk(unittest.TestCase):
    """A green head Codex has not reviewed: when pr-wait tells the agent to ask, and when it holds off."""

    def poll(self, comments: list, limited_ago: float | None, green_ago: float = 900) -> tuple[int | None, str]:
        state = tempfile.TemporaryDirectory()
        self.addCleanup(state.cleanup)
        pr = {"state": "OPEN", "baseRefName": "main", "headRefOid": HEAD, "mergeStateStatus": "CLEAN",
              "author": {"login": "owner"}, "viewer": "owner", "baseRef": {"target": {"oid": "c" * 40}},
              "comments": {"nodes": [codex_summary(OLD, "completed"), *comments]},
              "reviews": {"nodes": []}, "reviewThreads": {"nodes": []}, "url": "u"}
        checks = {"ci": {"bucket": "pass", "link": "l", "description": ""}}
        with mock.patch.object(pr_wait, "STATE_DIR", Path(state.name)):
            w = pr_wait.Watcher("o/r", 1, "ready", 20)
        w.baseline = False
        w.required = {"ci"}
        w.prev_snapshot = [("ci", "pass")]
        w.green_since[HEAD] = time.time() - green_ago
        w.state.update(head=HEAD, head_seen=time.time() - 1000)
        w.fetch_pr = lambda: pr
        w.fetch_checks = lambda: checks
        w.same_patch = lambda *_: False
        w.codex_limited_at = lambda: None if limited_ago is None else time.time() - limited_ago
        out = io.StringIO()
        with mock.patch.object(pr_wait, "STATE_DIR", Path(state.name)), contextlib.redirect_stdout(out), \
                mock.patch.object(pr_wait, "gh", side_effect=AssertionError("no GitHub calls in tests")):
            try:
                w.poll()
            except SystemExit as stop:
                return stop.code, out.getvalue()
        return None, out.getvalue()

    def test_an_ask_under_the_on_behalf_note_counts(self):
        code, out = self.poll([ask(60)], limited_ago=None)
        self.assertIsNone(code, out)

    def test_an_ask_waits_for_a_slow_answer_before_calling_codex_unavailable(self):
        # Codex once answered 9 minutes after the ask, after a merge on "unavailable".
        code, out = self.poll([ask(570)], limited_ago=None)
        self.assertIsNone(code, out)
        code, out = self.poll([ask(16 * 60)], limited_ago=None)
        self.assertEqual(code, 1)
        self.assertIn("has not answered", out)

    def test_never_asked_and_not_limited_says_to_ask(self):
        code, out = self.poll([], limited_ago=None, green_ago=360)
        self.assertEqual(code, 1)
        self.assertIn("comment `@codex review`", out)

    def test_no_ask_while_codex_is_out_of_usage(self):
        code, out = self.poll([], limited_ago=300)
        self.assertIsNone(code, out)
        self.assertIn("out of usage", out)

    def test_an_ask_that_hit_the_limit_is_asked_again_once_it_passes(self):
        code, out = self.poll([ask(3000)], limited_ago=2900)
        self.assertEqual(code, 1)
        self.assertIn("comment `@codex review`", out)
        self.assertNotIn("has not answered", out)


if __name__ == "__main__":
    unittest.main()
