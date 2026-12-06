<img src="assets/icon.svg" width="64" height="64" alt="">

# trellis

A ready-made setup for repos that AI agents build and maintain. It copies how Theo runs
[T3 Code](https://github.com/pingdotgg/t3code) (hundreds of merged PRs a day from a three-person
team) and his [tstack](https://github.com/t3dotgg/tstack) skills, adapted for one person on the
$20 Claude and $20 ChatGPT plans, private GitHub repos, no paid services, and T3 Code.

You describe what you want. Agents prove the change, get it reviewed by GPT-6.2 Sol, open the PR,
watch CI, and merge it. Checks they can't skip keep the repo healthy, and a gardener
fixes whatever keeps tripping them up.

## Set up Trellis for your workflow

Fork and clone Trellis, then open the clone in your coding agent. Paste this prompt to get
a setup that fits your tools, budget, and project.

> Read `SETUP.md` and help me adapt Trellis to how I work. Start by asking what you can't
> infer about my workflow and my first project.

The [setup guide](SETUP.md) works for existing projects and new ones.

This public copy is read-only. Make changes in your own fork.

## Start

Run these commands on Linux with Bash, Git, Python 3, and GNU sed.

```bash
./install.sh                       # once per machine: global skills and instructions
./new-repo.sh ~/code/my-app        # each new repo
```

Then open the folder in T3 Code and say what you want built. The first agent picks the stack and
sets up its checks. Push it to a private GitHub repo whenever you like:
`gh repo create my-app --private --source . --push`. To add the setup to an existing repo, point
`new-repo.sh` at it: it adds only the files the repo lacks.

`./install.sh` is safe to rerun. It links the skills into `~/.claude/skills` and `~/.codex/skills`,
writes one marked block into `~/.claude/CLAUDE.md` and `~/.codex/AGENTS.md`, leaving the rest of
those files alone, and adds Claude Code hooks: one refuses `sleep` of 10 seconds or more, and one
keeps a T3 Code thread's title at "❓N " while N questions to the founder are open.
`./install.sh --uninstall` removes them all.

## What you get

**Global layer** (`global/`, every repo on this machine)

| Skill | What it does |
|---|---|
| `full-send` | The default for code changes: prove it, review it, file it, babysit it, merge it. |
| `full-stop` | The same, but stops with the PR ready for you. Say "full stop" or "don't merge". |
| `cross-review` | Review sized to risk: self-review, or GPT-6.2 Sol (high) for up to 2 rounds. |
| `council` | Changes that would be hard to undo (auth, money, real data, going live): two Sol reviewers with different lenses, 2 rounds and a closing check, blocking only on a real defect. Agents choose it. |
| `file-pr`, `babysit-pr` | Short PRs that lead with the problem; CI watched without polling. |
| `modernize`, `takeover` | Revive old PRs honestly; finish someone else's work with credit. |
| `leaving-pr-comments` | Agent comments say which model wrote them. |

`global/instructions.md` holds the working rules and your settings (review models, round caps,
merging). Edit it there and rerun `./install.sh`.

**Template** (`template/`, copied into each repo)

- `AGENTS.md` in the shape of t3code's: the founder's note, glossary, ways to hurt yourself, hit every
  surface, testing rules, PR rules, the fix ladder (code, then checks, then prose), docs rules,
  taste, and dated lessons. `CLAUDE.md` points to it; `.claude/skills` points to `.agents/skills`.
- Skills: `stack-setup` (picks the stack and wires the checks, with Theo's lint specs and rule
  modules ready to switch on), `prove` (cheap, direct proof), `garden` (the gardener; `scripts/garden-due` says when it is due).
- `scripts/check`: one command, changed files only, cached, timed. The same command runs in the
  pre-push hook and in CI. `scripts/guard` keeps the fence and the agent-doc budget intact.
  `scripts/garden-lint` enforces suppression reasons, quarantined skips, and no focused tests in any
  language, and keeps every folder on a row of `AGENTS.md` "Areas" and each doc under 20 KB.
  `scripts/facts` prints the repo state in one call, and `scripts/facts <area>` one area.
  `scripts/sweep` deletes finished worktrees and stale temp files; the scheduled garden run starts with it.
- CI built for 2,000 free minutes a month: one Linux runner, shallow checkout, cancelled superseded
  runs, docs-only changes skip the full run.
- `t3.json` runs setup in every new T3 Code worktree. A PR template shaped like t3code's PRs:
  reproduction on main, evidence, tests, and what was left out.

## Keeping it healthy

The template's `AGENTS.md` asks the first agent in a T3 Code repo to schedule a daily thread that
runs the `garden` skill once 15 PRs have merged since its last run. It reads merged PRs and agent
threads, finds repeated mistakes, useless tests, slow checks, and stale guidance, and fixes each at
the highest level it can.

trellis maintains itself the same way: see `AGENTS.md`, run `scripts/check`, and use the
[template behavior eval](evals/template-behavior/README.md) when changing text agents read.

## License

Trellis is available under the [MIT License](LICENSE).

## Credits

Built on MIT-licensed work by Theo Browne and T3 Tools Inc. See [NOTICE.md](NOTICE.md).
