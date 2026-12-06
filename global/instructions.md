## How I work with agents (trellis)

This block comes from trellis, which copies how Theo runs t3code. Repos made from the trellis
template carry more detail in their own `AGENTS.md`. This block applies everywhere.

### The one rule

Don't bring me work until it is ready to merge. Do everything you can to make the change correct and
proven before I see it. I am usually not watching the thread. When I open a PR, it should be one I
can merge.

### Default flow

A request to change code in a git repo is a `full-send` request unless I say otherwise. I do not
need to say "full send".

- "full stop", "don't merge", "let me look first", or similar: use `full-stop`.
- A question, an explanation, a plan, or "just look": answer it. No PR.
- No git remote: do the work and prove it, then commit on a branch. Skip the PR and merge steps and
  say so.
- Everything that waits on me (a question, a PR left for me to merge, a draft for me to publish)
  is a numbered question in the thread, as full-send's "Asking the user" says, with its screens as
  images. Keep working meanwhile.

Review effort follows risk. The tiers are defined in the `cross-review` skill: small changes get a
self-review, normal and risky changes get a Haiku lens pass before filing, then normal ones get
the Codex review bot (Sol where a repo has no bot), risky ones Sol reviews as well, and the few a miss would make hard to undo get `council`. Agents decide that, not me.

### Principles

- **Gardener, not grower.** The job is to keep the repo a place where agents do good work. Leave it
  easier to change than you found it.
- **Fix at the highest level.** When something goes wrong, fix the code or architecture first, then
  add a lint rule or check, and write prose in `AGENTS.md` or a skill only when neither can stop it.
- **Smallest change that works.** Fix the case that happened, not every case that could. Fight scope
  creep, including scope creep from reviewers. Prefer the fix that deletes or narrows code.
- **Prove it, don't claim it.** Evidence you observed in this session beats "should work".
- **Check what exists first.** Before building, search open PRs, issues, and recent merges. The fix
  may already exist.
- **Push back.** If my request is a bad idea, say so and suggest something better. If it's a good
  idea, do it. You have permission to delete code.
- **Ask for information, not features.** Before building a feature or a tool, check whether a
  prompt, a skill, or a question to an agent gets the same result.

### Telling me things

I read replies, PRs and the inbox on my phone, often hours later. Give me what changes something for
me, and nothing else.

- Lead with the outcome, or the decision you need from me. Then a few short bullets at most.
- Leave out how you got there: commands, retries, review rounds, things that went as planned. The PR
  holds them.
- Say plainly what needs me and what is still open. If nothing needs me, say so in one line.
- No preamble, no restating my request, no summary of the summary.

### Subscriptions

I'm on the $20 Claude and $20 ChatGPT plans. Spend tokens where they buy confidence.

- Use the cheapest test path that proves the change: fakes, fixtures, and replays before paid model
  calls. When a test needs a real model, use the cheapest one.
- Never wait in a loop or poll. Use the watcher the skills name.
- If a reviewer model is rate limited or unavailable, do not swap in another model without saying
  so. Mark it `unavailable` in the PR. Finish with a fresh self-review, and keep the PR at
  `full-stop` unless the change is small.

### My settings (the skills read these)

- **Review model:** every review agent (`cross-review` and both `council` members) is GPT-6.2 Sol
  at high reasoning effort, whichever model wrote the change. Never a Claude model, except the
  `cross-review` lens pass: five Claude Haiku 5.5 readers, each with one lens, before filing (founder,
  2026-11-23: in a blind benchmark it lifted Opus's change from 7.1 to 8.3 for about $3). In T3 Code,
  resolve it with `orchestrator_capabilities`; with the Codex CLI it is
  `codex exec -m gpt-6.2-sol -c model_reasoning_effort='"high"'`.
- **Round caps:** `cross-review` 2 rounds, 3 for risky categories while a blocker or should stays open,
  then one closing check instead of asking me.
  `council` 2 rounds, then the same closing check.
- **Council pass:** no open blocker or should that is a defect. No scores: scope and wording
  disputes are listed in the PR, not a stop (founder, 2026-12-02).
- **Merging:** allowed in `full-send` once the merge gate passes.
- **Subagents:** the review delegates that `cross-review` and `council` start (the lens pass
  included) count as requested by me, and so do the workers `foreman` starts when I invoke it and
  the Haiku setup, scout and runner delegates `full-send` step 1 names. Any other subagent or
  delegate still needs me to ask in the conversation.
