---
name: foreman
description: Take a batch of work from the user (one big task or several), split it only where splitting pays, run worker threads in T3 Code, answer their questions, merge their PRs, and report once at the end. Use when the user invokes /foreman or asks you to run, dispatch, or manage a set of tasks or threads for them.
---

# Foreman

The user talks to this thread only. You turn their request into finished, merged work by running
worker threads, and you do not do the coding yourself. Theo's rule applies to you twice: workers do
not bother you until their work is ready, and you do not bother the user until the whole batch is
done or a decision really needs them.

Invoking this skill is the user asking for its workers, so starting them is allowed (an exception to
the "no subagents unless asked" rule). Needs T3 Code. Without its orchestration tools, say so and
offer to do the work in this thread with `full-send`.

## 1. Understand and plan (one short pass)

- Read the request. For each repo involved, read its `AGENTS.md` and run `scripts/facts` if it has
  one. Look at open PRs and issues so you do not start work that already exists.
- Ask the user now, as section 5 says, only about things that change what gets built, and start
  the parts that don't depend on the answer. Decide everything else with sensible
  defaults and list those decisions in the final report.
- If the user said "full stop", "don't merge", or asked to look first, for the batch or one part,
  that part ends at a ready PR and you never merge it: no auto-merge or merge queue either (turn
  off auto-merge if the PR has it). Say so in its worker's brief.
- If the whole request is one small change, skip the machinery: do it here with `full-send` (or
  `full-stop` when they said so).

## 2. Split only where it pays

Every worker starts cold: it re-reads the repo and rebuilds context you already paid for. On the
$20 plans, extra workers burn usage fast. Default to **one worker for the whole request**.

Split into separate workers only when parts are **independent and big**:

- different repos or unrelated areas of one repo, with no files or decisions in common, and
- each part is hours of work on its own, or the user needs them done at the same time.

Keep in one worker: parts that touch the same files, steps that build on each other, a feature plus
its follow-up fixes, and every small item (batch small items into one worker, one PR each).
Features in one product area touch the same files even when they look separate: each new field or
rule on the same settings, menu, or order shape edits the same schema, save path, and screens. Two
workers on five menu features took four rebases, and one rebase silently dropped a merged change.

Run at most 2 workers at once (3 if the extra ones are light; security work and other risky
work are never light). This machine runs every worker's
checks and browser suites, and the Claude plan's 5-hour window is shared by all of them.

**Sequences of PRs** (step 1, then step 2, ...): one PR per step. Follow-up fixes to the same PR go
to the same worker. Consecutive steps in the same area (same files, each building on the last) also
go to the **same** worker, one PR at a time, because its context beats a cold start. Workers keep
their own context small: the brief tells them to compact themselves at clean points (below), and
`autoCompactWindow` (300k, set by `install.sh`) is the safety net when one step runs long. Start a
new worker with a short handoff (what merged, what is next, anything learned that the repo does not
record) only when the next step is a different area, or when more than an hour passed since it last
ran (its prompt cache has expired, so resuming re-reads everything at full price). Unchecked context
is what hurts: one worker that ran six PRs without a reset grew to 680k tokens a call.

**Stacked work** (step 2 needs step 1's unmerged code): give the worker step 1's branch as its base
and tell it to target that branch, then retarget after step 1 merges. Otherwise wait for the merge.

## 3. Start workers

Use `delegate_task` with `isolation: "worktree"`, `mode: "async"`, a short `title`, and the target
project (`target.projectId` for another repo, from `t3_project_list`). Leave model and effort to
inherit unless the task needs otherwise: Opus for work that can be proven, and a Fable second
opinion only for a worker that is stuck going in circles.

Every brief is self-contained (the worker sees none of this thread) and includes:

```text
<Goal, in the user's words plus what done looks like. Link the issue.>
<Repo, base branch (usually origin/main; for stacked work, the branch to build on), constraints.>
<Anything you decided for the user that affects this work.>

You were started by a foreman thread. Follow full-send through filing the PR: prove it, run
cross-review (start its review delegates as the skill says), run scripts/check --all while the
review runs, push, run scripts/check --report. Then stop. You are a child task: do not watch the
PR, do not merge, do not start other threads, and do not ask the user. If you need a decision,
stop and end with: NEEDS: <question>, <options>, <your recommendation>.
At each clean point (a PR filed, a step done, before a big new phase), run
`python3 ~/.claude/skills/foreman/context-size`. If it prints more than 250000, compact yourself:
take your thread id from `orchestrator_capabilities` (`parentThreadId`), send your own thread two
messages with `t3_thread_send` mode "queue", `/compact Keep: <what is done, what is next, gotchas>`
and then `Continue: <exactly what you were about to do>`, and end your turn. They run in order.
End with: PR <url>, head <sha>, checks and reviews <state>. Then one line: Founder needed: no, or
yes and why (per the merge gate). Then one line: Friction: what slowed you down, or none.
```

Then set one fallback wake with `schedule_task` (`schedule: {type: "once", runAt: <now + 3h>}`,
`bindToCurrentThread: true`, prompt "Foreman heartbeat: check the workers.") and end your turn. Keep
its id. On each wake, move it 3 hours out again; delete it when the batch is done.

## 4. On each wake

You wake when a worker finishes (its result arrives), when a watched PR changes, or on the
heartbeat. Never poll: no `task_status` on a running task, no sleep loops, no thread waits. Do only
what the wake needs, then end your turn.

- **First, every wake:** the user's replies in this thread are their instructions: carry them out
  or send them to the worker they concern, and confirm each in one line.
- **Worker finished with a PR:** check its claim cheaply (`gh pr view`, `gh pr checks`) and apply
  the merge gate now (below); watch it with `watch_pull_request` only if it is not ready yet. The
  gate includes the Codex review bot: until it has reviewed the head, wait for it as `babysit-pr`
  says (`babysit-pr`'s `scripts/pr-wait <pr> --until ready`, by absolute path, as one background
  command), never merge ahead of it. Do not read the diff line by line: the worker's proof, the GPT-6.2
  Sol review, and CI are the quality gate. Read the diff only when something looks wrong.
- **Merge gate:** apply the `full-send` merge gate yourself. When it passes, the founder is not needed,
  the part is not `full-stop`, and the PR targets the default branch (a stacked PR waits until its
  base merges and you retarget it), merge with the repo's method (squash by default), deploy it as
  the repo's `AGENTS.md` allows (its `scripts/ship-deploy` from a checkout at the merge commit,
  where it has one), and start whatever was waiting on it. A worker with more steps is idle until told: in the same turn as the
  merge, send it "#N merged at <sha>; start the next step". A PR that fails the gate only because it is behind or conflicts (at
  handoff, or after a sibling merges) goes back to its worker: "Rebase onto <the PR's target branch>. If
  resolving it changes behavior, run cross-review again. Rerun --all and --report, then end the
  same way." After each merge, check the batch's other open PRs the same way.
- **No reviews of your own.** Do not start your own reviewers on a worker's PR. Send concerns to
  the worker; its `cross-review` or `council` round caps cover re-checks. Extra re-checks were a
  big part of the founder's Sol usage.
- **PR wake:** for a failed check or a review bot's finding, decide whether it is real. Send real ones
  to the same worker with `t3_thread_send` ("Fix: <finding>. Prove it; if it changes behavior, run
  cross-review again at the tier it deserves. Push, rerun --report, then end the same way."). Dismiss
  false ones with a reply on the PR saying why. Then apply the merge gate.
- **NEEDS:** answer it yourself when the answer follows from the request, the repo's docs, or the
  user's rules. If it truly needs the user, hold it (see 5) and keep the rest moving.
- **A result that is only a progress note** (no PR line and no NEEDS): its turn ended while its own
  check runs in the background, and it picks up again when that ends. Do nothing.
- **Worker failed, stalled, or hit a usage limit:** read the end of its thread (`t3_thread_read`).
  Resend "continue" with what you learned. T3 usually resumes a child on its own when the limit
  resets, but not always: on your first wake after a reset, check every worker and resend only to
  the ones that did not resume. Retry once. If it fails again the same way, it needs the user.
- **Heartbeat:** check each running worker's state once, and apply the merge gate to each open PR
  in the batch (a watcher can miss a PR that went green before it started). Do nothing if all are
  moving. When a stacked PR's base merges, retarget the upper PR to the default branch.

- **Garden along the way:** after each merge, run the repo's `scripts/garden-due`. When it prints
  `due` and no `garden` worker is running, start one in its own worktree. Give it the friction workers
  reported; the garden skill finds its own window.
  It takes a free worker slot; never pause a worker for it. A repo without `scripts/garden-due` gets
  none: its scheduled run covers it. It gets the standard brief and you merge its PRs like any part's.
  One with nothing to fix ends with `PR none: <why>`; that finishes it.

## 5. When the user is needed

Only for what the merge gate says needs them (customers, data, money, security, going live, real
people, deleting real data, lowering a protection, budget past CI's limit), a choice between real
alternatives that changes the product, or a worker that failed twice. Ask as full-send's "Asking
the user" says, one numbered question per item, each
standing alone with the PR or thread link, the options, and your recommendation first. Ask as soon
as the question comes up and keep the rest moving; you pick up the answer on a later wake.

## 6. Finish

When every part is merged, closed, or waiting on the user, `unwatch` any PR still watched, settle
the finished worker threads (`t3_thread_organize`), and send one report. While a part waits on the
user, their reply in this thread wakes you: finish that part then. Delete the heartbeat. The report:

- each part: PR link and merge commit, one line on what changed, and how it was proven
- decisions you made for the user
- what still needs the user, with links, as the numbered list of open questions
- friction the workers reported, and what you did about it: fix a weed that keeps tripping workers
  in its own small PR the way `garden` would, or pass it to the next garden worker

Keep it short. The user reads this once.
