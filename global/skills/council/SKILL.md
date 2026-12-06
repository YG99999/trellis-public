---
name: council
description: Review from two GPT-6.2 Sol reviewers with different lenses, in a capped loop that stops only on real defects. Use for the hard-to-undo changes `cross-review` sends here (auth, money, deleting or migrating real data, going live), or when the user says 'council'.
---

# Council

Adapted from Theo's tstack `council`. Theo's council uses three model families. Here every member
is GPT-6.2 Sol at high effort (the user's settings), so the members differ by what they look for
instead: Theo found that giving reviewers different jobs ("how severe is the problem it fixes, how
likely is it to cause problems later, how likely is it to annoy me") brings out different findings.

Before an audit, address outstanding PR comments, fix known issues, and run relevant checks. Give
the council the updated implementation; do not defer known fixes until reviews return. If the user
wants to discard the implementation and explore new ideas, skip fixes to code being replaced.

## Members

Two delegates, both GPT-6.2 Sol at high reasoning effort, never a Claude model. Give each the same
request and context but a different lens:

- **Correctness:** does it do what the intent says, on every surface, without breaking callers,
  data, security, or concurrency?
- **Founder and scope:** is this the smallest change that does the job, would the founder be happy to
  merge it, and what will make it harder to change later?

If the user names members or lenses, use those. In T3 Code, use `orchestrator_capabilities` to
resolve the model, then `delegate_task` to start both delegates in parallel. Elsewhere, run two
`codex exec -s read-only -m gpt-6.2-sol -c model_reasoning_effort='"high"'` reviews.

If a member is unavailable or rate limited, report it instead of substituting. With one member
left, the council can still run, but the PR stops as `full-stop` does.

## Running it

Give each delegate the request and relevant context, including the repo's `AGENTS.md`. For review
or feedback, keep their work read-only. Ask each one for:

- a verdict, APPROVE or CHANGES;
- findings labeled blocker, should, or nit, each marked `defect` (wrong behavior, a broken
  caller, a security hole) or `scope` (more than the change needs);
- the one change that matters most.

No scores (founder, 2026-12-02): score bars stopped PRs over scope and wording, not bugs.

Count each full review pass as one round. A fresh review after fixes starts a new round.

Do not wait idle. When a result arrives, check its findings against the code at once and decide
what to fix while the other delegate runs. Do not edit files while a delegate still reviews the
same checkout. If the user marks a delegate as non-blocking, do not wait for it; treat a late result
as feedback and do not count its verdict.

If you agree with their recommendations, make the changes and request a fresh review after.

## Stopping

- **Pass:** no blocker or should marked `defect` is open. A defect is closed when it is fixed, or
  when you declined it with evidence and the member agreed in its next round. Open `scope` items
  and nits never block: list them in the PR.
- **Cap:** 2 rounds (the user's settings). After the cap, or when circling, run `cross-review`'s
  closing check once and act on its answer as `cross-review` says.
- **Circling:** stop early when a round repeats earlier findings, or when the diff grew by more
  than half since round 1 without a blocker that needed it. Say "we're running in circles" and go
  to the closing check.

Do not let repeated reviews result in scope creep. It is your job to fight to keep scope limited.
Fix blockers and real shoulds. Decline the rest with a reason and list them as follow-ups.

## Results

If the work ends in a pull request, put the results in the PR description, before the model and
harness line:

```markdown
## Council review

Rounds: 2, then a closing check: APPROVE

| Member | Round 1 | Round 2 |
| --- | --- | --- |
| Sol: correctness | CHANGES (1 blocker, 2 should) | APPROVE |
| Sol: founder and scope | CHANGES (1 should, scope) | CHANGES (scope only) |
```

Then the fixed, declined and open findings, each with its reason. If a member was unavailable,
write `unavailable`. Do not invent a verdict. If the PR is open, edit the description. Do not post
a comment for this. If there is no PR, put the same results in the final reply only.
