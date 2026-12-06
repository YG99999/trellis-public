---
name: stack-setup
description: Set up this repo's checks, tests, and agent docs for its stack. Run it when AGENTS.md says "stack: none" and a task adds real code, when a new language or app surface is added, or when the founder asks to set up or change the stack.
---

# Stack setup

The template ships stack-neutral. This skill turns it into a repo that fits its real stack, the
way t3code is set up for its own. Do it as part of the first task that adds real code, in the same
PR, unless the setup is big enough to deserve its own PR first.

Keep it small. Set up what this project needs now, not what it might need someday.

## 1. Decide the stack

If the founder named a stack, use it. Otherwise pick the boring, widely used default for what the task
builds, and say why in the PR. Prefer one fast formatter, one fast linter, one type checker, and one
test runner per language. Fit the weight to the project, but a small project still gets a formatter
and a linter: they are what catch agent mistakes cheaply. If a standard tool is missing, install it
when that takes one command and no system changes (for example `uv tool install ruff`, a dev
dependency). Otherwise use what the machine has, and name the gap in the PR's Friction line. [references/ecosystems.md](references/ecosystems.md) lists sensible
defaults; read only the section you need.

## 2. Wire the check

`scripts/check.steps` lists the steps `scripts/check` runs. Each line is:

```
<name> | <path regex> | <command>
```

- Fields are split on ` | ` (a pipe with a space on each side), so a regex like `\.(ts|tsx)$` and
  shell pipes inside the command both work.
- `<path regex>` is an extended regex matched against changed paths. The step runs only when a
  changed path matches. `.*` means always.
- `<command>` runs from the repo root. `{files}` becomes the matching changed files, quoted. Without
  `{files}`, the command runs once for the whole repo. With `--all`, `{files}` becomes every tracked
  file that matches.
- Order steps fastest first: format, lint, types, tests.
- The fast check stays under a minute, and a fast step over 2 minutes fails. Heavy suites (browser,
  visual, end-to-end) get `-` as their fast command so they run only with `--all`, which agents run
  before pushing a PR.
- Give test steps two commands: a fast one for the changed tests (and the test beside each changed
  file where the runner makes that cheap), and a full one for `--all`, which CI runs. Avoid
  "related tests" modes that follow imports: t3code found one leaf change selected 252 of 406 test
  files.

Then:

1. Add the toolchain setup to `.github/workflows/ci.yml` where the comment marks it, with the same
   `if:` the other steps use so a passing local check skips it. Cache dependencies. Stay on one Linux runner: the repo is private with 2,000 free minutes a month.
2. Add the install command to `scripts/setup.steps` so new worktrees get dependencies.
3. Add a `Dev` script to `t3.json` if the project has a dev server.
4. Run `scripts/check --all` and make it pass. Run `scripts/check` and note its time. Aim for under
   30 seconds on a small change. If it is slower, fix that now.

## 3. Turn on the rules that apply

[references/lint-specs.md](references/lint-specs.md) has Theo's general lint rules, written as
specs with cases. `scripts/garden-lint` already enforces the ones that work on any language. For the
rest, turn on now only the ones the stack's linter has built in (a config line, no custom code).
Theo's custom rules each grew from a mistake agents kept making, so write a custom rule only when
the gardener or a correction shows the mistake happening here; the spec is ready when it does.

[references/modules.md](references/modules.md) has rule modules for UI, servers and background
work, and i18n. Copy a module's rules into `AGENTS.md` only when the project has that surface.

## 4. Fill in AGENTS.md

Replace these placeholders. Keep each one short:

- the project name and the one-line description;
- the stack footguns you already know of;
- "Hit every surface" with the surfaces this project really has;
- "Areas": a row per area of the product, naming its docs, skills, folders and commands in
  backticks (`scripts/garden-lint` fails on a folder on no row), plus how to run the app;
- sensitive paths (auth, billing, migrations, release).

Then set `- stack: <what you chose>` in Setup state.

## 5. Make proof cheap

Add the cheapest path for the `prove` skill: a seed or fixture command, a fake for any paid or
external service, and how to run the app and capture it. Write the commands into the `prove` skill's
"This repo" section.

## 6. Budget and finish

Run `scripts/guard --update-budget` so `.agent-budget` matches the new docs, and name the growth in
the PR. Then continue with the task through `full-send`.
