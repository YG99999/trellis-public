---
name: cross-review
description: Review a change before it ships, with effort sized to its risk. Small changes get a self-review, normal changes get a Haiku lens pass and the Codex review bot (or one GPT-6.2 Sol reviewer where there is no bot), risky changes get an extra round, and the few that would be hard to undo go to council. Used by full-send and full-stop; also triggers on "cross review", "sol loop", or "review this".
---

# Cross-review

Adapted from Theo's tstack `sol-loop`, which reviews with GPT Sol in a loop. The reviewer is the
model the user's settings name: GPT-6.2 Sol at high effort. Theo found Sol "incredibly thorough at
reviews", and a reviewer from a different family than the author (usually Claude) catches things
the author's family misses.

Make the most minimal possible changes to satisfy the reviewer. Be careful of scope creep and don't
be scared to push back.

## Pick the tier

Decide the tier from the diff, not from how hard the work felt. Check the Council item below
first, then pick among the others. Write the tier and one line of reasoning in the ledger.

- **Small:** docs, comments, copy, config values, renames, or a few lines in one place where a test
  or a direct reproduction proves the result. No change to auth, data, or concurrency.
  Review: re-read the full diff yourself against the round 1 brief below, as if someone else wrote
  it. Fix what you find. No delegate.
- **Normal:** everything that is not small or risky. Review: the lens pass below, then, in a repo
  with the Codex review bot (the founder's repos have it), the bot's review of the filed PR is the
  review (`babysit-pr` waits for it). No Sol loop: the bot and Sol both spend the founder's
  ChatGPT plan, and doing both on every normal PR kept hitting its limit (founder, 2026-11-23).
  Without the bot: one GPT-6.2 Sol reviewer, up to 2 rounds.
- **Risky:** auth, permissions, secrets, payments, data deletion, migrations, concurrency or state
  races, CI and release workflows when they change what gets checked or released (making a check
  faster while it guards the same thing is not risky), a path the repo's `AGENTS.md` marks sensitive, or the user says
  so. Review: the lens pass below, then one GPT-6.2 Sol reviewer, with a third round while a
  blocker or should stays open (see Budget).
- **Council (you decide, without being asked):** any change, even a one-line config flip, where a
  miss would be hard to undo or would reach real people: auth, permissions, or secrets; money or
  payments; deleting or migrating real data; going live or emailing real people. Also when the user
  says "council". Everything else risky stays with one Sol reviewer: council costs two reviewers a
  round, and it was most of the founder's Sol usage.
- **After council:** a PR gets council once. When a skill later says to run `cross-review` again on
  it (a bot finding, a fix, a conflict resolution), that is the normal tier on the changed code
  only (with the Codex bot, its review of the new head), not a new council. Its base is the commit council last reviewed, not the
  merge base in Scope.

## Lens pass (normal and risky, before filing)

Five Claude Haiku 5.5 readers, one lens each, in T3 Code (outside it, the small-tier self-review
replaces it). In a blind benchmark it lifted an Opus change from 7.1 to 8.3 out of 10, for about $3
(founder, 2026-11-23). It is the only Claude reviewer; Sol rules below still apply to Sol.

- **Start each part's lenses as soon as that part is built and its tests pass,** while you build the
  next part. Write the part's diff to a file outside the repo (`git diff <base> -- <paths> > <file>`)
  and give that path. Reviewers given git checked out branches; given a file, they did not.
- `delegate_task`: model `claude-haiku-5-5`, `role: "review"`, `isolation: "shared"`, `mode: "async"`.
  Brief, word for word, then the intent and the lens:
  `Review the diff in <file> against the intent below. Read the diff first, then at most 6 other
  files by line range. Run no git. Edit nothing, start no agents, run no full check; one test file
  at a time is fine. Return at most 12 findings, worst first, one JSON line each:
  {"sev":"blocker|should|nit","file":"path:line","what":"...","case":"inputs -> wrong result"}.
  Only what you verified in the code. No prose.`
- Lenses, the ones the diff touches (most changes, all five):
  1. **L1 Money, validation, limits:** the server refuses every invalid input and nothing valid;
     contract, API and client agree; the largest valid input passes every limit on its way.
  2. **L2 Ways in and out, stale state:** each way in has a way out; refresh, retry, edits and changes
     mid-flow leave nothing out of sync; gates open exactly when they should.
  3. **L3 Every surface, reuse, scope:** every screen and output that should change does; reuse
     over copies; nothing beyond the intent; and the repo's product rules in AGENTS.md.
  4. **L4 Test strength:** each required case has a test that fails if the behavior breaks; no
     assertions on data the screen never renders.
  5. **L5 What used to work still works:** with the new option off or absent, every changed shared
     line behaves as before.
- Triage once: merge duplicates, check each claim yourself (a quarter to half were wrong), fix the
  real ones with the smallest change. List declined ones with a reason in the PR. Tag each fixed
  and declined finding with every lens that found it (`L1` to `L5`), so the gardener can see which
  lenses earn their keep.

## Budget

- Normal without the Codex bot: 2 rounds total. Round 1 is full. Round 2 checks only changed code and open findings.
- Extend to 3 only for risky categories, while a blocker or should stays open with evidence, or
  when the user asks.
- Stop early if a round returns only nits. Declined nits and comment, doc, or format-only fixes
  need no new round.
- One reviewer only. The reviewer must not start subagents or reviewers.
- Keep a ledger: id, severity, outcome, usage if returned. Never guess it.

## 1. Scope

Run `git status --short`. Do not stash, discard, or include unrelated changes. Limit review to the
change paths if they separate cleanly. Otherwise ask as full-send's "Asking the user" says, and
don't review until the answer says what is in scope.

Find the base after `git fetch origin`:

- PR: `gh pr view <n> --json baseRefName,headRefOid`. Check out the branch only if clean. Base:
  `git merge-base HEAD origin/<baseRefName>`.
- Local: `git merge-base HEAD origin/<default-branch>`. No remote: a base the user names, or `HEAD`
  for uncommitted changes only.

The change is base to working tree in those paths, with untracked files. Use one diff command all
rounds. State intent and out-of-scope in 1-2 sentences. Run covering checks (`scripts/check` in
trellis repos). Do not send code this change breaks. Note missing or pre-failing checks in the
brief.

## 2. Start the reviewer

The reviewer is GPT-6.2 Sol at high reasoning effort (the user's settings), whoever wrote the change.
Never use a Claude model as this reviewer (the lens pass above is the one Claude review).

In T3 Code, call `orchestrator_capabilities` and pick GPT-6.2 Sol and high effort from there.
Use `delegate_task` every round (`role: "review"`, `mode: "async"`). Save `taskId`. New
`clientRequestId` per round. `childThreadId` is storage, not the next target. Do not use
`t3_thread_send`, `create_threads`, or `t3_thread_launch` for review.

Outside T3 Code, use the Codex CLI in non-interactive, read-only mode with the brief on stdin:
`codex exec -s read-only -m gpt-6.2-sol -c model_reasoning_effort='"high"' -C <repo> - < brief`.
Record which model answered. If no route runs GPT-6.2 Sol, or it is rate limited, report `reviewer unavailable` in the ledger, do a small
tier self-review, and do not merge a normal change on that alone: stop as `full-stop` does. Do not
substitute a model without saying so.

Do not edit scoped files while review runs. Wait for the notice. Do not poll or start a second
reviewer. Timeout, error, or no reply is not approval.

Round 1 brief (delegates get no history):

```
Review only. Do not edit, commit, push, comment on PRs, or start subagents.
Repo: <abs path> Base: <sha> Intent: <intent> Out of scope: <scope> Checks: <results>
See: git diff <base> [-- <paths>]; git status --short (read untracked).
Read the repo's AGENTS.md first. Read surrounding code. Find bugs, broken callers, mismatch with
intent, and breaks of the repo's own rules. Skip style unless it hides a bug. Hold to the smallest
change. Flag code, tests, guards, or docs the intent does not need (docs that narrate the change or list
what the code already shows). Other paths, rare cases, small perf,
extra compat, hypothetical risks: nits.
blocker = intended case wrong. should = real bug callers will hit, in intent. nit = rest.
Reply:
VERDICT: APPROVE or CHANGES
S1 [blocker|should|nit] <file>:<line> <claim>. Fix: <suggestion> (stable ids)
```

## 3. Answer findings

Check each finding and severity yourself. Another path, rare case, hypothetical risk, or small cost
is a nit, whatever label it came with.

- Agree: smallest fix. Prefer delete or narrow over new lock, cache, helper, or option. Fix the case
  that happened. Add one focused test that fails without the fix, if intent needs it.
- Disagree: say why, with evidence (file:line, test, output).
- Out of scope or nit: decline in one line. List as follow-up.

Update the ledger. Re-run checks and `git diff --shortstat <base>`. If review grew the diff, cut
first. Do not agree just to end the loop.

## 4. Next round

Start one only if budget remains and a blocker or should is open, behavior code changed, or
approval does not cover the current behavior diff. Use a fresh `delegate_task` in T3 Code. Send the
round 1 brief, the ledger (`fixed:` / `disagree:` / `declined:` + evidence), the same base diff, and
the change since last round. Tell the reviewer: open ids and changed code only. Mark each old id
`resolved` or `still open: <reason>`.

## 5. Stop and ship

Agreed: APPROVE on the current behavior diff, no blocker or should open, no concern of your own.
A finding you declined or downgraded with evidence is closed only after the reviewer has seen your
reply: send it in the next round. If the reviewer then answers with nothing new, it counts as
agreed.
Stuck: an item stays disputed after two replies, or budget ends with a blocker or should open or
with fixes the reviewer has not seen. Budget end is not approval. Run one closing check, once per
PR: a fresh Sol reviewer gets the open ids, your replies with evidence, and the code changed since
its last round, and answers APPROVE or the ids that still block, each marked `defect` (wrong
behavior, a broken caller, a security hole) or `scope` (more than the change needs).

- APPROVE, or only `scope` ids: ship. List each `scope` item in the PR with both sides in a line,
  and file an issue if it is worth doing later.
- A `defect` you agree with: fix it, prove the fix, self-review it against the finding, and ship.
  No further round.
- A `defect` you dispute, or a change the repo's `AGENTS.md` says needs the founder: show both sides
  in 2-3 lines each and stop as `full-stop` does. The user decides.

The founder does not review PRs that stall on a review cap; a disputed scope request was most of them.

Do not push during the loop. When the PR is filed or updated, add above the model line:

`Reviewed with cross-review (<tier>): <N> rounds with <model>. Verdict: <approved|approved at closing check|self-review|self-review + Codex bot|unavailable>`

Record in the PR body: tier, rounds, model, what the reviewer changed, diff size before/after, fixed
and declined findings with reasons, usage if exposed (else say not). In chat, mention only what is
still unresolved.
