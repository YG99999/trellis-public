# {{PROJECT_NAME}}

{{One or two sentences: what this is and who uses it. The first agent to learn this fills it in.}}

## A note from the founder

I like ambitious ideas, simple systems, and software that feels obvious. Do not preserve complexity
just because it already exists. Do not introduce machinery because it looks architecturally
impressive. Understand the real constraint, then fight for the smallest model that makes the correct
behavior unsurprising.

Channel both "measure twice, cut once" and "yagni". Fight scope creep. Honor my intent in a minimal
and realistic way.

Agents write nearly all of the code here, and agents keep the repo healthy. I am usually not
watching. Bring me work when it is ready to merge, not before. Treat the rest of this file as good
defaults, not hard rules. My request in the conversation overrides anything here.

## How this repo works

This repo follows Theo's (t3code) way of working with agents. Your job is part gardener: build and
tend an environment where agent-written code grows in the right direction, and pull weeds the moment
you see them, because slop grows faster than weeds.

- **Every change ships end to end.** A code change runs the `full-send` skill: prove it, review it,
  file it, babysit it, merge it. "Full stop" or "don't merge" means `full-stop`. These workflow
  skills are global, installed from the founder's trellis repo (`./install.sh`). If they are missing,
  say so, and stop at a PR for the founder instead of merging.
- **Fix at the highest level.** See [When something goes wrong](#when-something-goes-wrong).
- **Checks are the garden fence.** `scripts/check` runs locally, in the pre-push hook, and in CI.
  Prose can drift; a failing check cannot.
- **The gardener runs when due** (see Setup state). The `garden` skill reviews what merged and what tripped agents up,
  and fixes the cause.
- **Platform work is real work.** When a task is harder than it should be because of the repo (slow
  checks, a confusing module, a missing fixture), fix that first in its own PR, then do the task.

## Setup state

Agents update these lines when the state changes. `scripts/facts` reads them.

- stack: none

When `stack` is `none` and the task adds real code, run the `stack-setup` skill first.

A daily scheduled thread in T3 Code runs the garden skill, which gardens only when
`scripts/garden-due` says due. When you work here in T3 Code and the repo has a remote, make sure
exactly one scheduled task runs daily with the prompt "Scheduled garden run: run the garden skill.",
updating an existing garden task's prompt and cadence rather than adding another. Do not record it
in the repo: the schedule lives on the machine.

## Glossary

Use these words the same way everywhere.

- **you** means the agent reading this file.
- **founder** means the person this repo belongs to. They direct the agents. "Owner" never
  means the founder.
- **user** means the person using what this repo builds.
- **check** means `scripts/check`, the one command for format, lint, types, and tests.
- **proof** means evidence you observed in this session (see `full-send`).
- **weed** means anything that makes the next agent more likely to make a mistake: a misleading
  doc, a useless test, a confusing name, a slow check, a creeping suppression.

{{Add project terms here as they appear. A glossary, not a feature index.}}

## The ways to hurt yourself

1. **Killing by pattern.** Never `pkill -f`, `pgrep | kill`, or `kill` a PID you found by matching
   a name or path. Your own agent process may match, and other dev servers run on this machine. Kill
   only a PID you captured at spawn, or the owner of your port after confirming its working directory
   is yours.
2. **Writing to real data.** Never point a dev server or test at the founder's real database, config,
   or accounts. Copy real data into your sandbox; data flows in, never back out.
3. **Detaching processes.** Run dev servers and builds from your own shell so they end with your
   session. Do not detach them with `nohup`, `setsid`, `tmux`, or `systemd-run` unless asked.
   Detached servers run for weeks and fill RAM.
4. **Tools in `/tmp`.** A reboot or cleanup removes them. Keep tools under `scripts/`.
5. **Skipping the fence.** Never use `--no-verify`, never delete or weaken a check to get green,
   and never silence a lint without a written reason. Fix the cause or say so loudly.

{{Add stack-specific footguns here when you find one the hard way.}}

## Before you start

- Run `scripts/facts`. It prints the branch, base, setup state, check steps, and open PRs in one
  call. Run it before you search for any of those.
- In a fresh worktree, `scripts/setup` may still be running. While `.t3/setup-running` names a live
  PID, wait. It ends with `.t3/setup-done` or `.t3/setup-failed`. With no marker, or a marker whose
  PID is gone (`scripts/facts` says which), run `scripts/setup`.
- Search open PRs, issues, and recent merges for the same problem before you build. A +1 on an
  existing fix beats a second fix.
- Test your theory of a bug before you build on it.
- Every script prints its usage with `help`. Do not read a script's source to learn its usage.

## Hit every surface

The most common defect is a change that works on the path you tested and is missing everywhere
else. Before calling work done, walk this list and say which entries applied:

- **Entry points.** A behavior reachable one way (a page, a command, an API route) is often reachable
  another way. Fixing one is not fixing the feature.
- **Clients and platforms.** Every app surface and OS the project supports.
- **Contracts.** Anything that crosses a boundary (API, file format, schema) changes on both sides.
- **Reverse states.** If you added a way in, add the way out and the way to see it. Close needs
  reopen. A one-way door is a bug.
- **Docs.** Check whether the change makes existing guidance wrong, including this file.

{{stack-setup adds the surfaces this project really has.}}

## Verifying

- While you iterate, run `scripts/check`: the fast checks for changed files only. The pre-push hook
  runs it too.
- Checks run on this machine first. Run `scripts/check --all` once when the PR is ready to push
  (start the review first and let it run meanwhile); after each push, run `scripts/check --report`.
  It posts the result as the commit's `local-check` status, and CI then skips the hosted run, saving
  the repo's Actions minutes. A full pass is reused for the same content, and a later docs-only
  change reruns only the fence.
- If `scripts/check` gets slow (it prints its time), that is a weed. Make it fast again before you
  go back to the feature. Slow checks block agents harder than they ever blocked people.
- Make proof cheap. Prefer fakes, fixtures, replays, and seed data copied from real data over paid
  calls and empty databases. An empty database is a bad test. When a check needs a paid model, use
  the cheapest one.
- User-visible changes get one integrated pass in the real app. The `prove` skill says how.

### What to test

- Test behavior that can break: state machines, data and persistence, migrations, parsing of
  external formats, auth and permission guards, protocol translation, race fixes, and the logic a
  bug fix changed. Leave out tests for what types already guarantee, trivial logic, copy text,
  smoke runs, mock-call mirrors, callback wiring, and static markup.
- Extend before you add. When an existing test or table covers the behavior, add a row or an
  assertion there. Write a new test only when no case fits.
- Test at one layer: the lowest one that fails on `main`. Do not repeat the case in a wrapper test
  or at each call site.
- A bug fix's proof depends on the bug. Logic, data, state, and protocol bugs get a failing test
  first, then the fix. Purely visual bugs get before/after captures and no test.
- Never wait on sleeps, polling, or wall-clock time in tests. Await the event or result that marks
  the milestone. A test that needs a timeout or a retry to pass is wrong; flaky tests are fixed, not
  retried.
- A skipped test needs a tracking issue on the line above: `quarantine: #123 <why>`, unless it is a
  runtime guard with its reason (`test.skip(!env, "needs X")`). Focused tests
  (`.only`) never land. `scripts/check` enforces both.

## Pull requests

- Follow `full-send` (default) or `full-stop`. They hold the proof rules and the merge gate.
- Conventional commit titles in plain language: `fix(api): retries no longer double-charge`.
- Fill in the PR template: what you saw on `main` and on the head, the tests, and what you left out.
- One request is one PR. Keep PRs small enough to review and to revert.
- UI changes need before/after images. Upload evidence to the PR; never commit PR-only assets.
- The founder approves only what matters: product behavior or defaults nobody asked for, customer
  data, money, security, going live or reaching real people, deleting real data, raising
  `.agent-budget` past CI's limit, and lowering a protection (a suppression hiding a real problem, or
  a check removed with nothing guarding the same thing). Obvious improvements need no approval:
  replacing a slow or misplaced check, a dev-tooling suppression with its reason, deleting dead
  code. Explain them in the PR.

Sensitive paths get a careful review: `.github/workflows/`, the `scripts/check` script,
`scripts/hooks/`, `scripts/guard`, `scripts/garden-lint`.
{{Add paths that need the founder: auth, billing, migrations, release.}}

## When something goes wrong

When you are corrected, when a check or reviewer catches a mistake, or when you trip over the
repo, fix the cause at the highest level you can:

1. **The code.** Make the mistake hard to make: better names, a clearer module, one obvious way to
   do the thing. Do not do this with comments.
2. **A check.** A lint rule (with a test), a type, or a cheap CI check that measures what you care
   about. The `garden` skill shows how.
3. **Prose.** Only if 1 and 2 cannot stop it: a line in this file or a skill. Short, with the reason.

A correction is fixed only in the repo. An agent's private memory is not a level: other agents and
the gardener can't read it. Imagine a very smart engineer who has never seen this repo. Make it hard
for them to make a dumb mistake. If you were corrected, say in your reply which level you fixed it at.

## Documentation

Most code changes need no documentation change. Agents can read the code.

- A fact goes in its area's doc (Areas, above). `docs/decisions/` holds architectural decisions
  and their reasons, and traps that are hard to see from the source. Before adding a paragraph, ask what a maintainer would get wrong without it.
- Do not document every feature, list fields or methods, narrate control flow, keep file catalogs,
  or append PR summaries.
- A local reason the code can't show goes in a short comment beside it.
- When a decision changes, rewrite or remove the old text. Do not append a second account.
- This file changes only when the repo changes or a lesson earns a line. Keep it short:
  `.agent-budget` measures it.

## Plans and work artifacts

- Do not commit plans, research notes, or scratch files. Keep them outside the repo.
- A merged PR is the record. Track open work in issues.

## Taste

- Complexity belongs at the boundary. Core logic stays pure; UI stays dumb; handlers decode input,
  call one function, and map errors.
- Inferred types over annotations where the language allows. `any` and its cousins are the enemy.
- Default to no comment. Write one only for a constraint, an external quirk, or an invariant the
  code can't show, in one line where you can and four at most.
- Reuse what exists. A new helper, component, or dependency needs a reason the existing ones fail.
- Agents need permission to delete. You have it. Dead code, dead tests, and dead docs are weeds.
- If a rule here fights the task in front of you, say so loudly and get the founder's sign-off before
  breaking it.

## Areas

Read an area's docs before working in it (`scripts/facts <area>` adds its PRs). Anything new joins
a row in its PR, or `scripts/garden-lint` fails.

| Area | Docs and skills | Code and commands |
|---|---|---|
| repo: checks, agent workflow | this file, `.agents/skills/garden/`, `.agents/skills/prove/`, `.agents/skills/stack-setup/` | `scripts/check`, `scripts/guard`, `scripts/garden-lint`, `scripts/garden-due`, `scripts/hooks/`, `scripts/setup`, `scripts/facts`, `scripts/sweep` |

{{stack-setup adds a row per area of the product above, and the commands to run the app here.}}

## Lessons

Dated rules learned the hard way. The gardener adds them with the evidence and removes them when
they stop being true. Each one says what happened, what to do, and why.

{{none yet}}
