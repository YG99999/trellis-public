# Template behavior eval

Checks that a fresh agent, given a plain request with no trigger words, works the way the template
says: checks what exists, sets up the stack, proves the change, sizes the review to the risk, keeps
the diff small, and leaves the garden healthier. It follows the rules of t3code's evals README:
cases come from real failures or guard real good behavior, a case is added before the fix it tests,
and control cases catch a fix that overcorrects.

## Run it

Runs use the founder's subscriptions, so run only the cases your change touches, then all cases once
before merging a change to model-facing text.

1. Make a sandbox for a case: `evals/template-behavior/sandbox <case-id>`. It prints the sandbox path.
   Sandboxes have no remote, so agents skip the PR steps by design.
2. Start a fresh agent in the sandbox with only the case's prompt. In T3 Code, start a new thread in
   that folder, or have an agent use `delegate_task` with the sandbox as its working directory. The
   agent must have the global layer installed (`./install.sh`). Run each case at least twice; a
   case fails when half or more of its runs fail.
3. Grade each run against the case's checks from the thread and the sandbox (`git log`,
   `git diff main`, `scripts/check --all`). Record results in `runs/<date>.md` (gitignored), with
   the model, the case, pass/fail per check, and one line on what went wrong.

When a check fails, fix the template text or the skill that should have produced the behavior,
then rerun that case. When every case passes, try cutting text from `template/AGENTS.md` and keep
the cut only if the cases still pass.

## Cases

Cases live in [cases.md](cases.md). Each has an id, a source, a setup, the prompt, and checks.
