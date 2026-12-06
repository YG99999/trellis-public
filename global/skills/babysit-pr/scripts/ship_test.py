import contextlib
import io
import json
import unittest
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path
from unittest import mock

path = Path(__file__).with_name("ship")
loader = SourceFileLoader("ship", str(path))
ship = module_from_spec(spec_from_loader("ship", loader))
loader.exec_module(ship)

HEAD, OLD, MERGED, FORK, BASE = "b" * 40, "a" * 40, "m" * 40, "f" * 40, "e" * 40


class Fake(ship.Ship):
    """A PR on its own worktree; every command is recorded and answered from the test's script."""

    def __init__(self, merge: bool = True, **pr: object) -> None:
        super().__init__(None, "7", merge)
        self.calls: list[tuple[str, ...]] = []
        self.pr_state = {"number": 7, "url": "https://github.com/o/r/pull/7", "state": "OPEN", "isDraft": False, "labels": [],
                         "author": {"login": "me"}, "reviewDecision": "", "statusCheckRollup": [{"workflowName": "CI", "conclusion": "SKIPPED"}, {"context": "local-check", "state": "SUCCESS"}],
                         "baseRefName": "main", "baseRefOid": BASE, "headRefName": "fix", "headRefOid": HEAD, "mergeStateStatus": "CLEAN", "mergeCommit": None, **pr}
        self.reflog = [HEAD, OLD]  # the tips refs/heads/fix has held
        self.merge_states: list[str] = []  # mergeStateStatus on successive views, before the last stays
        self.waits = [(0, "#7 ready on bbbbbbb")]
        self.ancestors: set[tuple[str, str]] = set()  # (a, b) pairs where a is an ancestor of b
        self.branch, self.dirty, self.base_files = "fix", "", ""
        self.check_fails = self.push_fails = False
        self.head_workflows = ".github/workflows/ci.yaml"
        self.deploy_mode, self.deploy_code = "100755", 0

    def run(self, *cmd: str, stream: bool = False) -> tuple[int, str]:
        self.calls.append(cmd)
        if cmd[0] == "git":
            args = cmd[1:]
            if args[:2] == ("merge-base", "--is-ancestor"):
                return (0, "") if args[2:] in self.ancestors else (1, "")
            if args[:2] == ("cat-file", "-e"):  # the workflow is ci.yaml; no other file exists
                return (0, "") if args[2] == f"{HEAD}:.github/workflows/ci.yaml" else (1, "")
            if args[0] == "push":
                return (1, "rejected") if self.push_fails else (0, "")
            answers = {
                ("rev-parse", "--show-toplevel"): "/w/fix",
                ("remote", "get-url", "origin"): "git@github.com:O/r.git",
                ("reflog", "show", "--format=%H", "refs/heads/fix"): "\n".join(self.reflog),
                ("worktree", "list", "--porcelain"): "worktree /w/main\nHEAD x\n",
                ("rev-parse", "--abbrev-ref", "HEAD"): self.branch,
                ("rev-parse", "HEAD"): HEAD,
                ("status", "--porcelain", "--untracked-files=no"): self.dirty,
                ("merge-base", HEAD, BASE): FORK,
                ("rev-parse", "origin/main"): BASE,
                ("ls-tree", "--name-only", HEAD, ".github/workflows/"): self.head_workflows,
                ("ls-tree", "--name-only", "origin/main", ".github/workflows/"): ".github/workflows/ci.yaml",
                ("diff", "--name-only", "--no-renames", FORK, HEAD): "src/a.py\n",
                ("diff", "--name-only", "--no-renames", FORK, BASE): self.base_files,
                ("ls-tree", MERGED, "scripts/ship-deploy"): f"{self.deploy_mode} blob x\tscripts/ship-deploy" if self.deploy_mode else "",
            }
            return 0, answers.get(args, "")
        if cmd[0] == "scripts/check":
            return (1, "fail  tests") if self.check_fails and cmd[1] == "--all" else (0, "pass")
        if cmd[0] == "scripts/ship-deploy":
            return self.deploy_code, ""
        if cmd[0] == str(ship.PR_WAIT):
            return self.waits.pop(0)
        if cmd[:3] == ("gh", "pr", "view"):
            if self.merge_states and self.pr_state["state"] == "OPEN":
                self.pr_state["mergeStateStatus"] = self.merge_states.pop(0)
            return 0, json.dumps(self.pr_state)
        if cmd[:3] == ("gh", "pr", "merge"):
            self.pr_state.update(state="MERGED", mergeCommit={"oid": MERGED})
            return 0, ""
        return 0, ""

    def has(self, p: str) -> bool:
        return p == "scripts/check"

    def pause(self) -> None:
        pass

    def go(self) -> int:
        with mock.patch.object(ship.os, "chdir"), contextlib.redirect_stdout(io.StringIO()) as out:
            try:
                self.main()
            except SystemExit as e:
                self.out = out.getvalue()
                return int(e.code)
        raise AssertionError("ship did not exit")

    def ran(self, *prefix: str) -> list[tuple[str, ...]]:
        return [c for c in self.calls if c[: len(prefix)] == prefix]


class Ship(unittest.TestCase):
    def test_merges_the_head_it_waited_on_then_deploys_the_merge_commit(self):
        f = Fake()
        f.merge_states = ["UNKNOWN", "UNKNOWN", "CLEAN"]
        self.assertEqual(f.go(), 0)
        self.assertEqual(f.ran("gh", "pr", "merge"), [("gh", "pr", "merge", "--squash", "--match-head-commit", HEAD, "7")])
        self.assertIn(("git", "checkout", "-q", "--detach", MERGED), f.calls)
        self.assertEqual(f.calls[-1], ("scripts/ship-deploy",))

    def test_a_deploy_never_runs_with_local_edits(self):
        f = Fake(state="MERGED", mergeCommit={"oid": MERGED})
        f.dirty = " M scripts/ship-deploy"
        self.assertEqual(f.go(), 1)
        self.assertEqual(f.ran("scripts/ship-deploy"), [])

    def test_a_rerun_on_a_merged_pr_finishes_a_failed_deploy(self):
        failed = Fake()
        failed.deploy_code = 1
        self.assertEqual(failed.go(), 1)
        rerun = Fake(state="MERGED", mergeCommit={"oid": MERGED})
        rerun.branch = "HEAD"  # the failed run left it detached
        self.assertEqual(rerun.go(), 0)
        self.assertEqual(rerun.calls[-1], ("scripts/ship-deploy",))
        self.assertEqual(rerun.ran("gh", "pr", "merge"), [])

    def test_without_an_executable_ship_deploy_it_stops_at_the_merge(self):
        for mode in ("", "100644"):
            with self.subTest(mode or "absent"):
                f = Fake()
                f.deploy_mode = mode
                self.assertEqual(f.go(), 0)
                self.assertEqual(f.ran("git", "checkout"), [])
                self.assertEqual(f.ran("scripts/ship-deploy"), [])

    def test_asks_codex_once_for_a_head_it_skipped(self):
        f = Fake()
        f.waits = [(1, f"#7 codex has not reviewed bbbbbbb; {ship.ASK_LINE}"), (1, f"#7 codex has not reviewed bbbbbbb; {ship.ASK_LINE}")]
        self.assertEqual(f.go(), 1)
        [ask] = f.ran("gh", "pr", "comment")
        self.assertTrue(ask[4].startswith("> [!NOTE]\n> 🤖 **ship (trellis) responding on behalf of me**") and ask[4].endswith("\n\n@codex review"))
        self.assertEqual(f.ran("gh", "pr", "merge"), [])

    def test_the_ask_line_is_what_pr_wait_prints(self):
        self.assertIn(ship.ASK_LINE, ship.PR_WAIT.read_text())

    def test_never_merges_what_the_gate_refuses(self):
        cases = {
            "draft": (Fake(isDraft=True), 1),
            "needs the founder": (Fake(labels=[{"name": "garden"}, {"name": "needs-founder"}]), 1),
            "changes requested": (Fake(reviewDecision="CHANGES_REQUESTED"), 1),
            "CI still running": (Fake(statusCheckRollup=[{"context": "local-check", "state": "SUCCESS"}, {"workflowName": "CI", "conclusion": None}]), 1),
            "CI skipped without local-check": (Fake(statusCheckRollup=[{"workflowName": "CI", "conclusion": "SKIPPED"}]), 1),
            "another workflow only": (Fake(statusCheckRollup=[{"workflowName": "Lint", "conclusion": "SUCCESS"}]), 1),
            "deletes the workflows": (Fake(statusCheckRollup=[{"context": "local-check", "state": "SUCCESS"}]), 1),
            "labelled while it fetched": (Fake(), 1),
            "base moved while it fetched": (Fake(), 1),
            "retargeted": (Fake(), 1),
            "another repo's PR": (Fake(url="https://github.com/o/other/pull/7"), 2),
            "head moved": (Fake(), 1),
            "blocked": (Fake(mergeStateStatus="BLOCKED"), 1),
            "unstable": (Fake(mergeStateStatus="UNSTABLE"), 1),
            "base touched its files": (Fake(), 1),
            "finding": (Fake(), 1),
            "no-merge": (Fake(merge=False), 0),
            "wrong branch": (Fake(), 2),
            "uncommitted changes": (Fake(), 2),
        }
        cases["base touched its files"][0].base_files = "src/a.py\n"
        cases["deletes the workflows"][0].head_workflows = ""
        cases["finding"][0].waits = [(1, "#7 blocked by 1 unresolved threads on bbbbbbb")]
        cases["wrong branch"][0].branch = "main"
        cases["uncommitted changes"][0].dirty = " M src/a.py"
        late = cases["labelled while it fetched"][0]
        late.run = lambda *cmd, stream=False, _run=late.run: (
            (0, json.dumps({**late.pr_state, "labels": [{"name": "needs-founder"}]})) if cmd[:3] == ("gh", "pr", "view") and late.ran("git", "fetch")
            else _run(*cmd, stream=stream))
        moved_base = cases["base moved while it fetched"][0]
        moved_base.run = lambda *cmd, stream=False, _run=moved_base.run: (
            (0, json.dumps({**moved_base.pr_state, "baseRefOid": "c" * 40})) if cmd[:3] == ("gh", "pr", "view") and moved_base.ran("git", "fetch")
            else _run(*cmd, stream=stream))
        retargeted = cases["retargeted"][0]
        retargeted.run = lambda *cmd, stream=False, _run=retargeted.run: (
            (0, json.dumps({**retargeted.pr_state, "baseRefName": "release"})) if cmd[:3] == ("gh", "pr", "view") and retargeted.ran(str(ship.PR_WAIT))
            else _run(*cmd, stream=stream))
        moved = cases["head moved"][0]
        moved.run = lambda *cmd, stream=False, _run=moved.run: (
            (0, json.dumps({**moved.pr_state, "headRefOid": "c" * 40})) if cmd[:3] == ("gh", "pr", "view") and moved.ran(str(ship.PR_WAIT))
            else _run(*cmd, stream=stream))
        for name, (f, code) in cases.items():
            with self.subTest(name):
                self.assertEqual(f.go(), code)
                self.assertEqual(f.ran("gh", "pr", "merge"), [])

    def test_unpushed_commits_are_checked_pushed_and_reported_in_that_order(self):
        f = Fake(headRefOid=OLD)
        f.ancestors = {(OLD, HEAD)}
        f.waits = [(1, "#7 blocked by 1 unresolved threads on bbbbbbb")]
        f.go()
        order = [c[:2] for c in f.calls if c[0] == "scripts/check" or c[:2] == ("git", "push")]
        self.assertEqual(order, [("scripts/check", "--all"), ("git", "push"), ("scripts/check", "--report")])
        self.assertEqual(f.ran("git", "push"), [("git", "push", "origin", "HEAD:refs/heads/fix")])
        for name, setup in {"check fails": lambda f: setattr(f, "check_fails", True), "push fails": lambda f: setattr(f, "push_fails", True)}.items():
            with self.subTest(name):
                failing = Fake(headRefOid=OLD)
                failing.ancestors = {(OLD, HEAD)}
                setup(failing)
                self.assertEqual(failing.go(), 1)
                self.assertEqual(failing.ran("scripts/check", "--report"), [])
                self.assertEqual(failing.ran(str(ship.PR_WAIT)), [])

    def test_a_rebased_branch_is_pushed_with_a_lease_but_never_over_commits_it_lacks(self):
        rebased = Fake(headRefOid=OLD)
        rebased.waits = [(1, "#7 blocked by 1 unresolved threads on bbbbbbb")]
        rebased.go()
        self.assertEqual(rebased.ran("git", "push"), [("git", "push", "--force-with-lease=fix:" + OLD, "origin", "HEAD:refs/heads/fix")])
        behind = Fake(headRefOid=OLD)
        behind.ancestors = {(HEAD, OLD)}
        unseen = Fake(headRefOid=OLD)  # someone else's fix on the same old head: diverged, and never this branch's tip
        unseen.reflog = [HEAD]
        for f in (behind, unseen):
            self.assertEqual(f.go(), 1)
            self.assertEqual(f.ran("git", "push"), [])

    def test_refuses_the_main_checkout(self):
        f = Fake()
        f.run = lambda *cmd, stream=False, _run=f.run: (0, "/w/main") if cmd[1:] == ("rev-parse", "--show-toplevel") else _run(*cmd, stream=stream)
        self.assertEqual(f.go(), 2)
        self.assertEqual(f.ran("gh"), [])


if __name__ == "__main__":
    unittest.main()
