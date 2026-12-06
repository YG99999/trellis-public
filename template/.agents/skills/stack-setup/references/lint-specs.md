# General lint rules

These come from t3code's custom lint plugin (`oxlint-plugin-t3code`), where each rule exists because
agents kept making the same mistake. They are written as specs so they can be built for any stack.
Each rule needs tests that fail without it.

`scripts/garden-lint` already enforces the rules marked **built in**, for every language. For the
others, implement them in the stack's linter when they apply.

## require-suppression-reason (built in)

Every directive that disables a lint, type, or static-analysis diagnostic states why.

- Pass: `// eslint-disable-next-line no-console -- CLI output is the product`
- Pass: `#[expect(clippy::too_many_arguments, reason = "mirrors the C API")]`
- Pass: a comment line directly above that starts with `reason:`.
- Fail: `// @ts-ignore`, `# type: ignore`, `# noqa: E501`, `//nolint` with no reason.

Why: suppressions creep like ivy. A reason makes each one a decision someone can check later, and the
merge gate sends new suppressions to the founder.

## no-unreasoned-skip (built in)

A skipped or ignored test has `quarantine: #<issue> <why>` on the line above or the same line.

Why: skipped tests rot silently. The issue keeps the debt visible.

## no-focused-test (built in)

`.only`, `fit`, `fdescribe` never land. They silently skip the rest of the suite.

## doc-size and area-map (built in)

`doc-size`: a Markdown file under `docs/` stays under 20 KB. `area-map`: when `AGENTS.md` has an
`## Areas` table, every unit of the repo is named on a row: each `apps/*` and `packages/*`, each
`.agents/skills/*`, each doc under `docs/` but its README, each entry of `tools/` and `scripts/` by
its stem (a command and its `tools/` file share one: `scripts/menu` covers `tools/menu.mts` and
`tools/menu-photos.mts`), and every other top-level folder but dot-folders. Not with `--staged`.

Why: agents spent most of their time finding where an area's knowledge lived; a doc that grew into a
catch-all made each of them read all of it, and a new folder nobody mapped is where that starts.

## no-low-value-comments

Flag comments that restate the next line's names, narrate steps, record history ("changed this
to..."), or explain the fix just made. Cap comment blocks at 4 lines. Allow comments that state a
constraint, an external quirk, or an invariant.

Why: agents over-comment. Low-value comments go stale and mislead the next agent.

## no-wall-clock-in-tests

Tests do not measure elapsed time (`Date.now()` deltas, `performance.now()`, `time.time()`
differences) or assert on durations. Assert on events and counts.

## no-real-time-wait-in-tests and no-polling-loop-in-tests

Tests do not `sleep`, `setTimeout`-wait, or loop until a condition. They await the event, result,
or deferred value that marks the milestone, or use the framework's fake clock.

## no-test-timeout-or-retry

Tests do not set per-test timeouts or retries. The project timeout is the ceiling. Flaky tests are
fixed, not retried.

## no-test-in-loop

Tests are not generated inside plain loops. Use the framework's table form (`it.each`,
`pytest.mark.parametrize`) or named subtests (`self.subTest`, `t.Run`) so each case has a name.

## no-em-dash-copy

User-facing text does not use em dashes. Agents overuse them, and they mark text as generated.

## no-unreasoned-state-sync (UI frameworks with effects)

Every effect that syncs one piece of state into another states its reason with a suppression and a
reason. Derive in render and act in handlers instead.

## no-native-title-tooltip (web UI)

Use the project's tooltip component, not the `title` attribute.

## component restyle guard (UI component libraries)

Shared UI primitives own their look. Callers pick a `variant` or `size` instead of overriding the
primitive's height, radius, padding, focus ring, or colors with classes. Layout classes (width, flex,
margin, position) belong on the parent.
