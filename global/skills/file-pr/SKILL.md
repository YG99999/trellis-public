---
name: file-pr
description: File a concise pull request. Use when the user asks to file, open, or create a PR, and as the filing step of full-send and full-stop.
---

# File PR

Adapted from Theo's tstack `file-pr`.

Before filing, check whether a PR for this branch already exists. Review the diff locally against
the base branch (usually `origin/main`) to make sure its contents match the goal. One request is one
PR.

PR titles usually become commit messages, so follow the repository's title conventions. Look at
recently merged PRs and Git history for examples. Use a conventional commit prefix in plain
language. Prefer a concise, human-readable title that explains why the change matters:

BAD

> ❌ perf(server): negotiate permessage-deflate on the websocket

GOOD

> ✅ perf(server): cut websocket frame size by 70%+ with gzipping

## Description

Use the repo's `.github/pull_request_template.md` when it has one. Otherwise write it the way
t3code's merged PRs read. Report what you observed, not how you got there: no investigation story.
Either way, when an earlier merged PR introduced the bug you fix, add `Escape-of: #<n>` (one line
per PR), so the gardener can count what review missed.

- **Opening, no heading:** the problem and what changes for the user, in a sentence or two, based on
  the user's original prompt. Then `Fixes #<n>` if an issue covers it.
- **Reproduction on main** (bug fixes): the commit, the steps, and the failure you saw.
- **Evidence:** what you ran or looked at on the head commit, and what you saw. "Tests pass" alone
  is not proof. UI changes need before and after images; motion or timing needs a short video.
- **Tests:** the test that fails without the fix (commit it alone, before the fix, when you can) and
  the checks you ran.
- **Not in this change:** what you left out on purpose: a nearby case, a follow-up, a limit. Skip it
  when nothing was left out.
- **Friction:** one line on what slowed you down in this repo. Skip it when nothing did. The
  gardener reads these.

BAD

> ❌ Removed implicit workspace carry-over from every "new thread" entry point (cmd+n / cmd+shift+o, sidebar v1/v2 buttons, command palette). New threads inherit only the project from context; branch, worktree, and env mode always come from the configured defaults. Deleted buildContextualThreadOptions, startNewThreadInProjectFromContext, and the v1 sidebar's seed-context machinery.

GOOD

> ✅ My "new worktree" default was ignored when starting new threads on existing worktrees. Super unintuitive. Now your preferences always apply.

Put review results (`cross-review` line or `council` table) just above the last line. End the
description with the public model name and harness that made the changes, for example
`Created with <model> in <harness>.` Include subagent models that wrote part of the change. Use the
model name the harness reports. If model identity is unavailable, name the harness without guessing
a model.

Upload PR evidence (screenshots, videos) to GitHub. Never commit PR-only screenshots or assets.

Before submission, check the title, description, quotes, and attachments for secrets and private
details.

Open a real PR rather than a draft so checks and bots run. If `gh pr create` fails because the
GraphQL rate limit is used up, open it through REST with
`gh api repos/<owner>/<repo>/pulls -f title=... -f head=... -f base=... -F body=@<file>`. In T3 Code,
link the PR to the thread right after creating it if the harness offers that. If the user also
asked to babysit it, or this is part of `full-send` or `full-stop`, continue with the `babysit-pr`
skill.

Do not post a follow-up PR comment unless it serves the user's request. When a comment is needed,
use the `leaving-pr-comments` skill.
