"""Tests for scripts/garden-due. Run: python3 -m unittest discover -s scripts -p '*_test.py'"""

import importlib.machinery
import importlib.util
import io
import subprocess
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

_loader = importlib.machinery.SourceFileLoader("garden_due", str(Path(__file__).with_name("garden-due")))
_spec = importlib.util.spec_from_loader("garden_due", _loader)
gd = importlib.util.module_from_spec(_spec)
_loader.exec_module(gd)

WINDOWS = [
    "Window: 2026-11-16 to 2026-11-23T18:36Z",
    "x\nWindow: 2026-11-23T18:36Z to 2026-11-24T10:00Z\n",
    "a garden fix with no window",
    "Window: <start> to <end>",
]


def merged(n, at="2026-11-25T08:00:00Z", labels=()):
    return [{"mergedAt": at, "labels": [{"name": l} for l in labels]}] * n


def run(open_prs=(), closed_prs=(), closed_issues=(), merged_prs=(), fail=None):
    """main() against a fake gh: the PR and issue lists it asks for, or a gh failure."""
    def gh(*args):
        if fail:
            raise fail
        if args[0] == "issue":
            return [{"body": b} for b in closed_issues]
        state = args[args.index("--state") + 1]
        return {"open": list(open_prs), "closed": [{"body": b} for b in closed_prs], "merged": list(merged_prs)}[state]
    out, err = io.StringIO(), io.StringIO()
    with mock.patch.object(gd, "gh", gh), mock.patch.object(gd.sys, "argv", ["garden-due"]), redirect_stdout(out), redirect_stderr(err):
        code = gd.main()
    return code, out.getvalue().strip() or err.getvalue().strip()


class GardenDue(unittest.TestCase):
    def test_counts_from_the_newest_window_end(self):
        since, said = gd.window_end(WINDOWS)
        self.assertEqual(since, datetime(2026, 11, 24, 10, tzinfo=timezone.utc))
        before = merged(30, "2026-11-24T09:59:00Z") + merged(1, "2026-11-24T10:00:00Z")
        self.assertEqual(gd.decide([], since, said, before + merged(14))[0], False)
        due, line = gd.decide([], since, said, before + merged(15))
        self.assertTrue(due)
        self.assertEqual(line, "due: 15 PRs merged since 2026-11-24T10:00Z (the last garden window's end; due at 15)")

    def test_a_window_end_with_an_offset_is_read_in_utc(self):
        self.assertEqual(gd.window_end(["Window: a to 2026-11-24T10:00+02:00"])[0], datetime(2026, 11, 24, 8, tzinfo=timezone.utc))

    def test_garden_prs_do_not_count(self):
        since, _ = gd.window_end(WINDOWS)
        self.assertFalse(gd.decide([], since, "", merged(14) + merged(5, labels=["garden"]))[0])

    def test_a_closed_issue_window_wins_when_it_is_latest(self):
        code, line = run(closed_prs=WINDOWS, closed_issues=["Window: 2026-11-24T10:00Z to 2026-11-25T09:00Z"],
                         merged_prs=merged(15, "2026-11-25T08:00:00Z") + merged(14, "2026-11-25T10:00:00Z"))
        self.assertEqual((code, line), (1, "not due: 14 PRs merged since 2026-11-25T09:00Z (the last garden window's end; due at 15)"))

    def test_with_no_window_every_merged_pr_counts(self):
        code, line = run(closed_prs=WINDOWS[2:], merged_prs=merged(15, "2026-01-02T00:00:00Z"))
        self.assertEqual((code, line), (0, "due: 15 PRs merged since 1970-01-01T00:00Z (no garden window yet; due at 15)"))

    def test_not_due_while_a_garden_pr_is_open(self):
        self.assertEqual(run(open_prs=[{"number": 330}], merged_prs=merged(40)), (1, "not due: garden PR #330 is still open"))

    def test_gh_failure_and_an_unreadable_window_exit_2(self):
        failed = subprocess.CalledProcessError(1, "gh", stderr="no git remotes found")
        self.assertEqual(run(fail=failed), (2, "garden-due: no git remotes found"))
        self.assertEqual(run(closed_prs=["Window: 2026-11-16 to 2026-13-01"])[0], 2)


if __name__ == "__main__":
    unittest.main()
