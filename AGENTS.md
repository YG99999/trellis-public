# trellis

trellis is the founder's framework for repos that agents build and maintain. It copies how Theo
runs t3code (github.com/pingdotgg/t3code), his skills (github.com/t3dotgg/tstack), and ts-rust's
dev-loop rules, adapted for one person on the $20 Claude and $20 ChatGPT plans, private GitHub repos,
no paid services, and T3 Code as the main tool.

Three parts:

- `global/`: the layer every agent gets on this machine. `instructions.md` (the founder's working
  rules and settings) and `skills/` (full-send, full-stop, cross-review, council, file-pr,
  babysit-pr, modernize, takeover, leaving-pr-comments, foreman). `install.sh` installs it.
- `template/`: the files every new repo starts with. `new-repo.sh` copies it.
- `evals/`: checks that a fresh agent actually follows the template.

This repo runs on its own philosophy, so read `template/AGENTS.md` too. Its rules apply here:
smallest change, prove it, fix at the highest level, full-send by default.

## Changing the framework

- **Keep Theo's wording** where it came from him. His rules came from real failures at hundreds of
  PRs a day. Adapt only what does not fit: models, paid services, his product. Note the source
  ("Adapted from Theo's tstack `x`").
- **Stack-neutral.** Nothing in `template/` may assume a language. Stack-specific rules go in
  `template/.agents/skills/stack-setup/references/`.
- **Always-loaded text is expensive.** `template/AGENTS.md` and `global/instructions.md` are read on
  every task in every repo. Prefer putting detail in a skill. Cut text when an eval shows the shorter
  version works as well.
- **Text agents read is model-facing.** When you change it, run the template-behavior eval cases it
  touches (`evals/template-behavior/README.md`). Add a case before fixing a behavior bug.
- **After a change to `global/` merges**, `git pull` the main checkout
  and run `./install.sh` there so this machine picks it up. It refuses to run from a worktree.
- **Upstream changes.** When the founder asks to sync with Theo, compare against fresh clones of
  t3code and tstack, carry over what is general, and say what you left out and why.

## Verifying

`scripts/check` runs everything fast: the template's unit tests, shell syntax, skill frontmatter,
and a scaffold test that builds a repo from the template in a temp dir and runs its fence. It takes
a few seconds. Run it before you push.
