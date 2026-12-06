---
name: garden
description: Tend the repo the way Theo does. Review what merged and what tripped agents up, find the weeds, and fix each at its cause. Runs from a daily scheduled thread when `scripts/garden-due` says it is due, and whenever the founder says "garden", "clean up the repo", or asks why agents keep making a mistake.
---

# Garden

From Theo: "Slop grows faster than weeds. If you are not constantly maintaining your garden, you
will very quickly come back to a garden that is composed primarily of weeds." This skill is the
gardener he is himself: someone quietly watching the stream of PRs, noticing the smells, and pulling
weeds before they spread.

A garden run produces at most a few small PRs, each through `full-send`. It never produces a report
without fixes, unless nothing needs fixing.

## 1. Look

Gather the evidence for the window since the last run: from the latest `Window:` end in a closed PR
or issue labelled `garden`; with none yet, every merged PR, as `scripts/garden-due` counts. Keep the output small; read summaries before full text.
A run whose prompt says "Scheduled garden run" starts with `scripts/sweep` (finished worktrees and
stale temp files; say what it freed), then `scripts/garden-due`: unless it prints `due`, end with its
line. Any other request to garden always gardens. A due run that finds nothing to fix records its window:
`gh issue create --label garden --title "garden: nothing to fix" --body "Window: <start> to <end>"`,
then `gh issue close` it (`gh label create garden` first if it is missing).

- **Merged PRs:** `gh pr list --state merged --search "merged:>=<date>" --json number,title,body`.
  Read each Friction line and review result.
- **Agent threads:** in T3 Code, list this project's recent threads and read the ones that were
  corrected by the founder, ran long, failed checks repeatedly, or hit the review cap. Look for the
  moment the agent went wrong and why.
- **Founder notes:** the founder's answers and corrections in this project's threads since the
  window. Each correction is a weed until the repo stops the next agent repeating it.
- **Agent memory:** each agent's memory (Claude's `~/.claude/projects/<project>/memory/`, Codex's
  and Devin's notes) and `AGENTS.local.md`. Move each project lesson into the repo at the highest
  level that fits; the other agents can't read memory. Leave lessons about one agent itself.
- **Checks:** `scripts/check --all` time, and the CI run times in the window
  (`gh run list --limit 30 --json name,conclusion,createdAt,updatedAt`). Note the monthly Actions
  minutes used against the 2,000 free.
- **What nobody writes down:** some weeds show only as counts. Per PR, count review rounds and
  verdicts (the `Reviewed with` line), `@codex review` requests, CI reruns, and hours from open to
  merge; from the agent threads, deploy retries and rollbacks. Check a count against what the tool
  really does before calling it a weed (read the timestamps): one Codex request per PR after a push
  is expected, while the same review blocker on half the PRs is a weed no Friction line named.
- **What review missed:** the window's `Escape-of: #<n>` lines, each with the tier and reviewers
  of `#<n>`, and the lens tags (`L1` to `L5`) on fixed and declined lens findings. A tier whose
  bugs keep escaping, or a lens that is mostly declined, is a weed.
- **What the review bot caught:** each Codex finding in the window, by kind (a missed surface, a
  stale state, a validation gap). A kind that shows up twice and no lens names goes into that
  lens's line in the `cross-review` skill (in trellis), so the lens pass catches it before the PR
  is filed.
- **Repo signals:** new suppressions (`git log -p --since=<date> | grep -E "disable|ignore|noqa|expect\("`),
  new skips, `.agent-budget` growth, tests added per PR, files that changed in many PRs.

## 2. Find the weeds

Name each weed with its evidence. The usual ones:

- **A repeated mistake.** Two agents made the same error, or the founder corrected the same thing
  twice.
- **Useless tests.** Tests that cannot fail, that repeat a case at another layer, that test what the
  types guarantee, or that mirror mock calls. Theo deleted half of T3 Code's tests (250k lines) and
  brought back 4.
- **Slow loops.** `scripts/check`, the dev server, or CI got slower. Agents wait on every one.
- **Misleading guidance.** A line in `AGENTS.md`, a skill, or a doc that is no longer true, or that an
  agent followed into a mistake.
- **Creeping suppressions** and skipped tests.
- **Friction** the PRs reported: missing fixtures, slow proof, confusing modules, flaky checks.
- **Scope creep** that review loops let through: PRs far larger than their goal.
- **A founder correction fixed only at the leaf:** one screen, one case, or an agent's memory, while
  the rule it names has no check, shared code, or line in the repo.

## 3. Find the stem

For each weed, find why it grew before you pull it. Ask the agent: when a bad test or a bad pattern
landed, read the thread that wrote it (in T3 Code you can read it directly) and find what led there.
A misleading doc, a bad example in the code, a missing check, or a vague skill is the stem. Fixing
the stem stops the next weed; fixing the leaf does not.

## 4. Fix it at the highest level

1. **The code.** Rename, restructure, delete, or add one obvious way to do the thing. Delete the bad
   example agents copied.
2. **A check.**
   - A pattern that should never appear becomes a lint rule with tests (see the `stack-setup`
     references for the spec format). Language-neutral rules go in `scripts/garden-lint`.
   - A number you care about (check time, bundle size, payload size, query count) becomes a cheap
     check that measures it and fails the PR when it regresses. Theo calls this the wooden stake
     that guides the plant. Keep it under a minute.
3. **Prose.** Only when 1 and 2 cannot stop it, in the narrowest place agents read when it applies:
   the area's doc (`AGENTS.md` "Areas") for one area, `AGENTS.md` "Lessons" for the whole repo, as
   `- YYYY-MM-DD: <what happened, with a number>. <what to do>. <why>.` Prefer editing or deleting an
   existing line over adding one.

Also:

- Delete tests that cannot fail, and fold repeated cases into one table.
- Remove lines from `AGENTS.md`, skills, and docs that are no longer true. Lessons that no longer
  apply go.
- Make slow checks fast again.

## 5. Ship it

Group fixes into small PRs by weed, each through `full-send`, labelled `garden` (create the label
if missing), with `Window: <start> to <end>` in the body (UTC, like `2026-11-24T10:00Z`), the end being when you gathered the evidence,
so the next run starts there and misses nothing that merged while your fixes were in review. Platform fixes do not change behavior,
so their proof is `scripts/check --all` plus evidence the weed is gone (the check now fails on the
bad pattern, the time dropped, the test count dropped with coverage of real behavior intact).

Shrinking `.agent-budget` is always welcome. Growing it needs a reason in the PR.

## 6. Report

End with a short report: weeds found (with evidence), what you fixed and at which level, what you
left and why, the check time and Actions minutes, and the single biggest friction for the next run.
In T3 Code, settle the thread when its PRs merge.
