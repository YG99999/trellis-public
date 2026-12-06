"""Tests for scripts/sweep. Run: python3 -m unittest discover -s scripts -p '*_test.py'"""

import importlib.machinery
import importlib.util
import os
import socket
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

_loader = importlib.machinery.SourceFileLoader("sweep", str(Path(__file__).with_name("sweep")))
_spec = importlib.util.spec_from_loader("sweep", _loader)
sweep = importlib.util.module_from_spec(_spec)
_loader.exec_module(sweep)

OLD = {"GIT_COMMITTER_DATE": "2020-01-01T00:00:00Z", "GIT_AUTHOR_DATE": "2020-01-01T00:00:00Z"}


def git(cwd: Path, *args: str, old: bool = True) -> None:
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com", **(OLD if old else {})}
    subprocess.run(["git", *args], cwd=cwd, env=env, check=True, capture_output=True)


class Worktrees(unittest.TestCase):
    def test_only_clean_idle_merged_worktrees_are_done(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            git(d, "init", "-q", "--bare", "-b", "main", "origin.git")
            git(d, "clone", "-q", "origin.git", "main")
            repo = d / "main"
            (repo / "f.txt").write_text("v1")
            git(repo, "add", "f.txt")
            git(repo, "commit", "-q", "-m", "start")
            git(repo, "push", "-q", "origin", "main")
            git(repo, "remote", "set-head", "origin", "main")
            git(repo, "config", "status.showUntrackedFiles", "no")
            for name in ("merged", "landed", "dirty", "unpushed", "recent", "busy", "paused", "hidden"):
                git(repo, "worktree", "add", "-q", "-b", name, str(d / name), old=name != "recent")
            git(d / "unpushed", "commit", "-q", "--allow-empty", "-m", "never pushed")
            (d / "dirty" / "notes.txt").write_text("work in progress")
            git(d / "hidden", "update-index", "--assume-unchanged", "f.txt")
            (d / "hidden" / "f.txt").write_text("edit git status cannot see")
            git(d / "merged", "commit", "-q", "--allow-empty", "-m", "squashed on merge")
            git(d / "merged", "push", "-q", "-u", "origin", "merged")
            git(repo, "push", "-q", "origin", "--delete", "merged")
            git(repo, "fetch", "-q", "--prune")
            (repo / ".git" / "worktrees" / "paused" / "rebase-merge").mkdir()
            shell = subprocess.Popen(["sleep", "60"], cwd=d / "busy")
            try:
                self.assertEqual(sorted(p.name for p in sweep.done_worktrees(repo)), ["landed", "merged"])
            finally:
                shell.kill()
                shell.wait()


class Temp(unittest.TestCase):
    def test_only_old_unhidden_entries_nothing_holds_are_stale(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            for name in ("old", "fresh", ".hidden", "listening", "open", "read", "checkout"):
                (tmp / name).mkdir()
                (tmp / name / "f").write_text("x")
            server = socket.socket(socket.AF_UNIX)
            server.bind(str(tmp / "listening" / "s"))
            long_ago = time.time() - 3 * 24 * 3600
            held = open(tmp / "open" / "f")
            (tmp / "checkout" / ".git").write_text("gitdir: /elsewhere/.git/worktrees/checkout")
            for name in ("old", ".hidden", "listening", "open", "read", "checkout"):
                for p in (tmp / name, *(tmp / name).iterdir()):
                    os.utime(p, (long_ago, long_ago), follow_symlinks=False)
            os.utime(tmp / "read" / "f", (time.time(), long_ago))
            agent = tmp / f"claude-{os.getuid()}"
            for name in ("ended", "running"):
                (agent / "project" / name).mkdir(parents=True)
            os.utime(agent / "project" / "ended", (long_ago, long_ago))
            outside = tempfile.TemporaryDirectory()
            (Path(outside.name) / "elsewhere").mkdir()
            os.utime(Path(outside.name) / "elsewhere", (long_ago, long_ago))
            (agent / "linked").symlink_to(outside.name)
            try:
                self.assertEqual(sorted(p.name for p in sweep.stale_temp(time.time(), tmp)), ["ended", "old"])
            finally:
                server.close()
                held.close()
                outside.cleanup()


if __name__ == "__main__":
    unittest.main()
