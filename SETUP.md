# Set up Trellis for your workflow

Trellis gives coding agents a repeatable way to make small changes, prove they work, and ship
them. The bundled settings reflect one maintainer's workflow. Use this guide with your agent to
adapt your copy before installing it or applying it to your first project.

## Ask what matters

If you're the setup agent, start here. Read [README.md](README.md), then inspect the Trellis clone
and the target project if it's available. Confirm the target path. Look at existing agent
instructions, package and toolchain files, checks, CI, and the Git remote. For a new project,
learn what the person wants to build before proposing a stack.

Use what you find to ask a short set of questions. Offer a practical default and explain the
tradeoff when the person is unsure.

| Decide | Ask about |
| --- | --- |
| Project | Is it new or existing? What should be easier after setup? Is it a local tool, a shared project, or a service people depend on? |
| Coding environment | Claude Code, Codex, T3 Code, or a combination? Which model should write changes in each environment? |
| Review and budget | Which subscriptions or API budgets are available? Which model or human should review? When is a self-review enough, and when is another reviewer worth the time or cost? |
| Shipping | Who opens and merges PRs? Should the agent stop for a review or merge after checks pass? If the project deploys, who approves it? |
| Maintenance | Do they want recurring upkeep? Which project-specific risks or failing checks already need attention? |

Summarize the choices and proposed file changes. Get confirmation of any unresolved choice that
would change global settings, spending, who can merge, or what can deploy. Continue inspecting
and preparing changes while those decisions are open.

## Adapt the Trellis clone

- Record shared workflow choices in [global/instructions.md](global/instructions.md).
  Select writing models in the agent app or provider's settings. Check the review skills under
  [global/skills/](global/skills/) for hard-coded models, handoffs, bot assumptions, and tool
  names. Update the instructions the selected skills actually use. A workflow with one
  subscription can use self-review for small changes and a human or available reviewer for
  higher-risk work.
- Put defaults that belong in future projects in [template/AGENTS.md](template/AGENTS.md).
  Keep project-specific decisions in the target repo's `AGENTS.md`. Align the template and skills
  with the chosen merge, deploy, and maintenance rules. Check for T3 Code worktree, watcher, or
  schedule assumptions if the person uses a different app.
- Verify that the selected models and tools exist in the chosen app. If a capability is missing,
  agree on a fallback such as human review before relying on it. For a machine-wide install, use
  `./install.sh --dry-run` to preview changes, then run `./install.sh` from the Trellis clone when
  the person wants those defaults available across projects.

## Apply it to the project

- **New project.** Run `./new-repo.sh <path> [name]` from Trellis using the confirmed target.
  Open the new repo in the chosen agent. Run
  [stack-setup](template/.agents/skills/stack-setup/SKILL.md) when setting up its first real
  code, or explicitly ask the agent to set up a known stack.
- **Existing project.** Work on a branch and record a baseline using its current checks. Run
  `./new-repo.sh <repo-root>` to add missing files. Review how the script wires Git hooks and
  reconcile existing instructions, CI, and check scripts by hand. Use
  [stack-setup](template/.agents/skills/stack-setup/SKILL.md) in the target repo to connect
  its real format, lint, type, and test commands where applicable.

Give the project a fast local check, a reproducible setup, and a CI check if it has a GitHub
workflow. Use small, representative changes to check that the setup can grow with the project.
A local tool may only need fast checks and a way to reproduce a bug. A customer-facing service
may also need release checks, integration tests, or stronger review around data and deployment.
Choose those based on how the project is used.

Run `scripts/check` in the Trellis clone and `scripts/check --all` in the target repo. Report the
chosen workflow, what passed, and anything the person still needs to decide. Use the agreed
merge and deployment rules for any follow-up work.
