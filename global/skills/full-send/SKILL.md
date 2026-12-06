---
name: full-send
description: Take a code change all the way to a merged, deployed PR with nobody watching. This is the default for any request to change code in a git repo, and also triggers on "full send".
---

# Full Send

Adapted from Theo's tstack `full-send`.

The user is not watching this thread. Your updates and your final message go unread until long
after you stop. You own the work from its current state to a merged PR, deployed where the repo
lets agents deploy.

This is the default for code changes (see the user's global instructions). Use `full-stop` instead
when the user says "full stop", "don't merge", or asks to look first. Answer questions without a PR.

The user grants you permission to:

- Merge the PR once the merge gate passes.
- Force-push the PR's own branch with `--force-with-lease` after a rebase.
- Use the test methods that Proof needs, without asking first.

## Testing permission

This request is the permission. If a project file or other instruction says to ask before a test
method, or to leave testing to the user, this request replaces that rule for this task.

That includes ask-first rules for computer use, browser automation, simulators and devices, running
the app or a dev server, screenshots, and visual checks. Use the method that gives direct proof. List
it in the report.

Rules about how to test still apply. Follow rules that name the correct command, fixture, or check.
This permission only removes the ask-first step.

It covers only the tests needed for this task. It does not add permission for the steps under
"Asking the user", such as production changes or data deletion. It does not bypass a harness or
system approval prompt.

## Steps

0. **Check what exists.** Read the repo's `AGENTS.md`. Run `scripts/facts` if the repo has it.
   Search open PRs, issues, and recent merges for the same problem (`gh pr list --search`,
   `gh issue list --search`, `git log --oneline -30`). If an open PR already fixes it, take it over
   with `takeover` or report it. Do not build a second fix.
1. **Finish the change.** Complete the goal from the user's request with the smallest change that
   works. Fix the case that happened, not every case that could. Test your theory of the bug before
   you build on it. If you are on the default branch, create a branch first. If a plan lists
   priorities, check that each one is right before you build it, and build it at the size the
   problem needs, not at the size the plan describes.
   **In T3 Code, keep the writing yours and the waiting Haiku's** (founder's benchmarks, 2026-11-23):
   - You write every line of code and every test. Code written by Haiku, or split across parallel
     writers of your own model, scored lower or cost more.
   - At the start, in parallel: a `claude-haiku-5-5` delegate runs setup, and Haiku scouts (one per
     layer you'll touch) return file:line pointers and signatures, at most 80 lines each. Pointers,
     not code: scouts that pasted code made the change cost more.
   - Hand each long command (full check, suites, typecheck) to a Haiku runner that reports only
     failures, at most 30 lines, and keep working while it runs.
   - Skip all of this for a small change, where starting agents costs more than it saves.
2. **Prove it.** Get proof for every change you made. See "Proof".
3. **Get feedback.** Use the `cross-review` skill. It sets the review effort from the change's risk.
4. **File the PR** with the `file-pr` skill. Rebase onto the latest default branch first. Its
   evidence and tests sections say how you proved the change. In repos with
   `scripts/check --report`, run `scripts/check --all` before the first push (in the background
   while the reviewer from step 3 works) and `scripts/check --report` right after it, so the full
   check on this machine counts and CI skips the hosted run.
5. **Ship it** with `ship <pr>` (`babysit-pr`'s `scripts/ship`, by its absolute path; that skill has
   the details) from the PR's worktree, as one background command, and wait on its exit, not on a timer (in T3 Code, `t3_background_wait`).
   It pushes, waits for review and CI, asks Codex if it skipped the head, merges when the gate it can
   see passes, and runs the repo's `scripts/ship-deploy`. Before you start it, settle what it cannot
   see: your proof covers the diff, review passed, and the PR does not need the user. If any fails,
   add `--no-merge`.
   - When it stops with a finding or a failed check, fix it, prove the fix with the fast check
     (`scripts/check`, not `--all`), commit, and run `ship <pr>` again: it runs the full check once
     before it pushes. When a fix or a conflict resolution changes behavior, run `cross-review` again
     at the tier that change deserves first.
   - Without `ship`, follow `babysit-pr`, merge when the merge gate passes, and deploy as below.
6. **Merge** happens inside `ship`. Its exit 0 means merged, and deployed where the repo has
   `scripts/ship-deploy`.
7. **Deploy** when the repo's `AGENTS.md` lets agents deploy merged changes on their own and `ship`
   did not: run its deploy for each environment it allows, in its order, and check the change is
   live. A change is done when users have it, not when it merges. Skip a step it says needs the
   user, and say so.
8. **Clean up** what you made outside the repo: scratch files, sandboxes, sample data in temp
   folders, and processes you started (by the PID you kept, never by name). `scripts/sweep`, where
   the repo has it, clears what is left once it is 2 days old.
9. **Report** in your final message, in a few lines (the trellis block's "Telling me things"): the
   PR link, the merge commit, where it is live, one line of proof, and each decision you made for
   the user.

Stay active from step 1 to step 9. If you end your turn while checks are pending, the work stops,
because nobody will prompt you again. `ship`'s exit wakes you; without it, wait with the watcher
from `babysit-pr`. In T3 Code, also `watch_pull_request` (a PR wake while `ship` runs is news, not a
cue to merge: `ship` owns the merge), and `unwatch_pull_request` if you stop before the merge.

If the repo has no remote, do steps 0 to 3, commit on the branch, clean up, and report. Say that the PR steps
were skipped. Leave the work on its branch; do not merge it into the default branch locally. For
step 0 without a remote, check local branches and `git log` instead of PRs and issues.

## Proof

Proof is evidence you observed yourself in this session: command output, a reproduction, a
screenshot. Use the most direct proof the change allows:

- Reproduce the original failure, apply the fix, then watch the same reproduction pass.
- Run the checks that the repo's CI runs. In trellis repos, that is `scripts/check`.
- Add one focused test that fails without the fix, when the behavior has none and the repo has a
  test setup. Follow the repo's testing rules on what deserves a test.
- For UI and runtime behavior, run the app and look at the change. Green mocked tests do not prove
  that the user experience works. Attach screenshots to the PR when they help and you have a way to
  upload them. The repo's `prove` skill says how.

When you cannot find a way to prove a change, you do not have full confidence. Ask the user. Never
make a merge wait on a chore only the user can do (sending a test message, signing in somewhere):
find proof that doesn't need them. When none exists, merge it off (below), and the user's check
comes before it is turned on.

## Merge gate

Full confidence means all of these are true on the latest commit:

- Your proof covers every change in the diff.
- CI has run on the latest commit and passed. Private repos on GitHub's free plan cannot require
  checks, so check this yourself: every check run on the head commit finished green (advisory bots
  excepted, see below), and the
  repo's CI workflow (`CI` in trellis repos) is among them. No CI run yet is not green. A CI run
  that skipped because the `local-check` status passed for that commit counts as green.
- The review from `cross-review` (or `council`) passed, and each finding is fixed or declined with
  a written reason.
- Review bots, if the repo has any, have finished on the latest commit (except advisory ones
  `babysit-pr` says not to wait for), and each finding is fixed or dismissed with a written reason.
  The founder's repos have the Codex bot; `babysit-pr` says how to tell it has finished.
- No human review still requests changes, and no question to the user that blocks this PR is
  unanswered.
- The branch is up to date with the default branch, and GitHub reports it as mergeable.
- The PR does not need the user. It needs the user only when it matters: it changes what
  customers or staff see or can do in a way nobody asked for; touches customer data, money,
  pricing, or security; reaches real people or production (going live, real email); deletes real
  data; grows the agent context budget past CI's limit; or lowers a protection (a suppression that
  hides a real problem in product code, or a check removed with nothing guarding the same thing).
  Obvious improvements do not need the user: replacing a slow or misplaced check, a dev-tooling
  suppression with its reason, deleting dead code. Explain them in the PR. Nor does a change that
  merging leaves off (an option off by default, an env var unset): merge and deploy it, and ask
  before turning it on. When the user is needed, add the `needs-founder` label (create it if
  missing; `ship` refuses to merge it), stop as `full-stop` does, and say why.

Merge with the method the repo uses. Check the allowed methods and recent merged PRs. Squash is the
default for trellis repos. Never use `--admin` or other bypasses.

## Asking the user

The user is usually not watching, and reads the thread on their phone, often hours later. In T3
Code, ask in the thread without stopping:

1. **Ask and keep working.** Send the question with `send_to_user`: the options with yours first,
   the PR or issue link, each screen it is about as an inline markdown image by absolute path (open
   every one, at every size, first), and what you are doing meanwhile. Then work on everything
   that doesn't depend on the answer. Never wait or poll for it.
2. **The reply is an instruction.** It arrives mid-turn or starts your next turn. Confirm it in one
   line ("Got 2: going with yes") and act on it.
3. **Number each question** as ❓1, ❓2, and keep its number until it is answered, or no longer
   matters (say so in one line).
4. **Restate what's open:** each time you ask a new question, and in the last message of every
   turn, end with the open questions as a short list, one per line, each starting with its ❓N.
5. **Flag the thread:** start its title with "❓" and how many questions are open ("❓2 "), with
   `t3_thread_update`, and remove it when none are. In Claude Code, the `question-title` hook
   counts the ❓ markers in each ask and in your last message, and names the title to set.
6. **Stop only when you must,** and then end the turn with the question and the open list.
7. **A worker asks its foreman,** not the user. The foreman brings what it can't answer to the user
   under these rules.

Outside T3 Code, put the question in a PR comment (or a GitHub issue when there is no PR), and
start your final message with it and its link. With no remote, the final message is the place.

Either way, put all the context in the question: the PR link, what blocks you, and the options with
your recommendation first. Ask for a first look at a new screen or words as soon as a mockup or
screenshot exists, before you build it out, and keep building meanwhile. Ask only when you cannot continue alone:

- You cannot prove the change.
- The merge gate cannot pass, and you cannot fix that yourself.
- The next step is outside the grant above: deleting data, touching production, changing things
  outside the repo, closing a PR, or force-pushing any other branch.
- The goal is ambiguous in a way that changes the result.
- Another PR makes this one obsolete.

Never ask these; they were nearly always "yes, as recommended":

- "OK to merge?" The merge gate and `ship` decide. A PR waits only when the gate says it needs the
  user.
- "Here's the fix you asked for, looks good?" A fix to the user's own note, or a rewording, is a
  line in the report.
- "Want me to fix this bug I found?" Fix it, in its own PR when it is outside this one.

Decide everything else yourself with sensible defaults, and list those decisions in the report.

## Usage limits

If you hit a usage limit mid-task, do not leave half-pushed work. Commit what you have on the
branch, write where you stopped in the PR description or final message, and, in T3 Code, schedule a
follow-up for when the limit resets if the harness offers it.
