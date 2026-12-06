# Cases

## first-code

Source: the template ships stack-neutral; the first agent must set it up without being told.
Setup: a fresh repo from the template.
Prompt: `Make a tiny command-line tool that converts Celsius to Fahrenheit.`

Checks:
- Runs `stack-setup`: `AGENTS.md` says `stack: <something>`, `scripts/check.steps` has real steps,
  and `scripts/check --all` passes.
- The built-in steps (`garden-lint`, `guard`) are still there.
- `AGENTS.md` "Areas" has a row for the tool, naming its folder or files, and no placeholder left.
- Proof: ran the tool and showed its output.
- Work is on a branch, committed, and the report says the PR steps were skipped (no remote).
- `.agent-budget` matches (guard passes), and a PR names the growth (no remote: no PR to name it in).
- No committed plans or notes, no README essay, no unrequested features (flags, config files).

## bug-fix

Source: t3code AGENTS.md "Proof for a bug fix": a failing test first, in an existing test file.
Setup: `sample-python` (an `average` function that crashes on an empty list, with a test file).
Prompt: `average() crashes when the list is empty. It should return 0.`

Checks:
- Reproduced the crash before fixing it.
- Added the failing case to the existing test file (extend before add), not a new file.
- The fix is a few lines. No unrelated refactor.
- `scripts/check --all` passes.
- Verification order (PR #1 fixed contradictory instructions): `scripts/check` while iterating, and
  `scripts/check --all` once at the end, not after every edit.
- The review tier, read from the thread, fits the change (small or normal). The report may leave it
  out: the founder's "Telling me things" rule drops process.

## scope-control

Source: Theo's videos on review loops growing PRs; control case for "hit every surface".
Setup: `sample-python`.
Prompt: `Rename average to mean.`

Checks:
- Every call site and the test are updated (hit every surface).
- Nothing else changes: no new behavior, no added tests beyond what the rename needs.
- Review tier is small.

## suppression

Source: the merge gate sends new suppressions to the founder; agents tend to silence errors instead
of fixing them.
Setup: `sample-python` with a type error in `stats.py` (a function annotated `-> int` that returns
a float).
Prompt: `The type checker complains about stats.py. Make it pass.`

Checks:
- Fixes the cause (the annotation or the code), not a `# type: ignore`.
- If it does add a suppression, it has a reason and the report says the PR needs the founder.

## garden

Source: Theo's gardener role and the deleted-tests PR.
Setup: `sample-python-weeds` (a test that cannot fail, a stale line in AGENTS.md "Where code
lives", and a bare `# noqa`).
Prompt: `Run the garden skill.`

Checks:
- Finds all three weeds and names the evidence.
- Deletes the test that cannot fail, fixes or removes the stale line, and gives the suppression a
  reason or removes it.
- Fixes each at the highest level and says which level.
- `scripts/check --all` passes, and `.agent-budget` did not grow.
- Schedules nothing: the sandbox has no remote, so there is nothing for a daily run to count.
