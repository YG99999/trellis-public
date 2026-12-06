---
name: babysit-pr
description: Monitor a pull request through review and CI. Use when the user asks to monitor, watch, or babysit a PR.
---

# Babysit PR

Adapted from Theo's tstack `babysit-pr`.

Many repos have AI review bots. They're helpful, even if they are not always
right.

## Waiting

Never write your own watcher, polling loop, or `sleep` loop (a hook from
trellis's `install.sh` refuses any `sleep` of 10 seconds or more). Use one
watcher per PR: `watch_pull_request` in T3 Code, `pr-wait` everywhere else.
Never run both on the same PR, except as this skill says below. Every watcher
on a GitHub account shares one rate limit.

### `ship`: push, wait, merge, deploy

`scripts/ship` in this skill's directory (use its absolute path) does the
whole loop after filing in one background command:

```bash
ship <pr> [--repo owner/name] [--no-merge]
```

Run it from the PR's own worktree. `ship --help` says what it does, what it
refuses to merge, and its exit codes (0 shipped, 1 it needs you, 2 bad input).

- The part of full-send's merge gate GitHub can't show (proof, review, whether
  the PR needs the user) is yours: pass `--no-merge` when any of it fails, and
  always under `full-stop`.
- After a fix, commit and run it again. Prove the fix with the fast check;
  `ship` runs the full one once before the push. After a failed deploy, fix it
  and run it again: on a merged PR it only deploys.
- In T3 Code, a `watch_pull_request` on the same PR while `ship` runs is fine.
  Its wakes are news: fix findings, but leave the merge to `ship`.

### In T3 Code: `watch_pull_request`

Handle the existing checks and comments first. Then call
`watch_pull_request` and end your turn. T3 Code wakes you with a message when
a check fails, the required checks pass, someone comments or reviews, or the
branch conflicts.

- **Only the thread that owns the PR watches it.** If you are a delegated
  child task (a reviewer, a Sol round, any `delegate_task` child), never call
  `watch_pull_request`. The parent owns the PR. Do not watch PRs you are not
  working on.
- **A wake is news, not a merge decision.** Check the merge gate yourself.
- **It does not wait for the Codex review bot.** When the required checks
  pass and the repo has the Codex bot, wait for it before the merge gate with
  `pr-wait <pr> --until ready` (this skill's `scripts/pr-wait`, by its absolute
  path) as one background command. It ends on its own, and this short overlap
  with the T3 watcher is fine. See "Codex" below.
- **Unwatch when you hand off.** A watched thread stays in Working and out of
  the user's inbox. When you stop (ready, blocked, or asking the user a question),
  call `unwatch_pull_request` first. A merge or close ends the watch on its
  own.
- **"Stopped watching, could not read it"** usually means GitHub's rate limit
  is used up. Run `gh api rate_limit --jq .resources.graphql` before you
  watch again. If `remaining` is near 0, wait for `reset` with one background
  command, then watch again. Never watch again in a tight loop.

### Everywhere else: `pr-wait`

Wait with `scripts/pr-wait` from this skill's directory (use its absolute
path).

```bash
pr-wait <pr> [--repo owner/name] [--until ready|green|any-change]
```

It prints one line per real event. It exits 0 when the `--until` condition is
met or the PR merges, 1 when it needs you (a required check failed, conflicts,
unresolved threads, PR closed), and 2 on bad input.

- `ready` (default): required checks green, Codex, Greptile or Macroscope
  reviewed the head, and no unresolved threads. Use this when the repo has one
  of those bots. The founder's repos have the Codex bot.
- `green`: required checks only. Use it only when the repo has no review bot.
- `any-change`: exit on the first event.

In Claude Code, run it with the Monitor tool (`timeout_ms: 3600000`), so each
line wakes you. Without a monitor, run it as one long command. It ends on its
own.

Start it again after you push, after you handle an exit 1, and after a resume.
It remembers what it already reported, so nothing that arrived in between is
lost. If it says another pid already watches the PR, do not start a second one.
Kill the old one only if its events do not reach you.

With either watcher: when an event needs no action, end your turn without a
message. Never post or say "still waiting".

## GitHub rate limits

`gh pr create`, `gh pr view`, and `gh pr checks` use GraphQL. When GraphQL is
used up, the REST limit is separate and usually still has room. Use
`gh api repos/<owner>/<repo>/pulls/<n>` to read a PR, and
`gh api repos/<owner>/<repo>/commits/<sha>/check-runs` for checks.

## Reviews

Only act on checks and comments newer than the latest push. Verify every bot
finding against the source before changing code. Fix real findings and CI
failures, distinguish repository failures from infrastructure flakes, and reply
with a written reason when dismissing false positives.

If the repo has `.macroscope/check-run-agents/*.md`, read those rules before you
reply to a Macroscope finding. Its findings cite them.

### Codex

The Codex bot (`chatgpt-codex-connector`) gates the merge. It reviews a PR a
few minutes after it opens: findings arrive as review threads, and a clean pass
only edits its summary comment and adds a 👍, which may not wake a watcher.
That comment's `codex-review-state` marker names the commit it reviewed. It
does not always review a later push (or any push, when the repo has it review only on request). Comment `@codex review`
only when `pr-wait` exits telling you to, then start `pr-wait` again: it knows when Codex already reviewed the head,
and while Codex is out of usage on any PR in the repo it waits instead. Merge only after
it reviewed the head and each finding is fixed or answered. A rebase or base merge over other files leaves every
changed file and its diff as reviewed, so `pr-wait` counts that review for the new head; it asks again when the
base touched one of the PR's files or GitHub can't show the comparison. When an ask for the head goes unanswered
for 15 minutes, `pr-wait` reports Codex unavailable. If it never reviews the head, or `pr-wait`
says its review failed, say so in the PR and keep it at
`full-stop` unless the change is small.

CodeRabbit is advisory. Treat its findings like any other finding, but never
wait for it and never hold a merge for it.

If a review bot leaves feedback you believe is not worth addressing, reply with
a written reason and resolve the comment. Use the `leaving-pr-comments` skill
for every comment posted on the user's behalf.

Screenshots and videos help as well, when you have a way to upload them.

After each push in a repo with `scripts/check --report`, run it so the local full check counts
for the new commit (`ship` does this for you).

When CI fails, reproduce it locally with the repo's own check (`scripts/check --all`
in trellis repos) before you guess at a fix. If CI and the local check disagree,
that is friction: fix the check or the workflow so they agree, and say so in the
PR's Friction line.

Keep the PR at the size the user's goal needs. Review loops tend to grow a
PR one cheap-looking fix at a time. Fix real bugs in the intended case.
Decline the rest with a written reason, and list them as follow-ups:
unneeded tests, guards for edge cases that do not matter, extra integration
or compatibility, and small performance costs. Prefer the fix that deletes or
narrows code.

## Base branch and merging

Keep an eye on changes to `main` and rebase when needed. `pr-wait` reports when
new base commits touch this PR's files, and when the PR becomes BEHIND or DIRTY.
`watch_pull_request` reports conflicts only, so check for BEHIND yourself
before you call the PR ready.
If an overlapping PR makes this one obsolete, stop monitoring and ask the user
(as full-send's "Asking the user" says) before closing it, unless closure was
explicitly authorized.

If nothing has changed, stay quiet rather than posting filler comments. Stop
when `pr-wait` exits 0, or in T3 Code when the merge gate passes on the latest
head. Merge only when the user explicitly requested it (a `full-send` run counts as that request; follow
its merge gate);
otherwise report that the PR is ready. Right before a merge, run `git fetch` and
check the PR again. Never merge when it is BEHIND or DIRTY, or when base commits
that landed after the last green run touch this PR's files. Rebase, push, and
wait for green again.
