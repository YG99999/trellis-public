# Ecosystem defaults

Sensible, boring defaults. The founder's choice wins. Prefer the fastest tool in each slot, because
agents run the check after every change.

## TypeScript and JavaScript

- Package manager: pnpm. Runtime: Node LTS, or Bun when the founder asks.
- Format: oxfmt or Prettier. Lint: oxlint (custom rules as an oxlint JS plugin, as t3code does).
- Types: `tsc --noEmit`, or the native TypeScript 7 checker (`tsgo`) when available.
- Tests: Vitest. Fast step runs the changed test files; the full command runs the suite.
- Unused code and dependencies: knip, as a `--all` step.
- Example steps:
  ```
  format | \.(ts|tsx|js|jsx|json|css|md)$ | pnpm exec prettier --check {files}
  lint   | \.(ts|tsx|js|jsx)$ | pnpm exec oxlint {files}
  types  | \.(ts|tsx)$ | pnpm exec tsc --noEmit
  test   | \.test\.(ts|tsx)$ | pnpm exec vitest run {files} | pnpm exec vitest run
  ```

## Python

- Package manager: uv. Format and lint: ruff (`ruff format --check`, `ruff check`).
- Types: pyright or mypy strict. Tests: pytest.
- Example steps:
  ```
  format | \.py$ | uv run ruff format --check {files}
  lint   | \.py$ | uv run ruff check {files}
  types  | \.py$ | uv run pyright
  test   | (^|/)test_\w+\.py$ | uv run pytest -q {files} | uv run pytest -q
  ```

## Rust

- Format: `cargo fmt --check`. Lint: `cargo clippy --all-targets -- -D warnings`.
- Tests: `cargo test` for the touched crates. Rust builds are slow: use a shared target dir, cap
  jobs, and keep the changed-files step scoped to the crate. Use `#[expect(lint, reason = "...")]`
  instead of a bare `#[allow]`.

## Go

- Format: `gofmt -l`. Lint: `go vet` and staticcheck. Tests: `go test ./<changed packages>`.

## Swift, Kotlin, and mobile

- Use the platform formatter and linter (swift-format, SwiftLint, ktlint). Builds are slow and
  minutes on macOS runners cost 10x: keep mobile builds out of default CI and prove locally on a
  simulator instead. Say so in the PR.

## Anything else

Pick the standard formatter, linter, type checker, and test runner. If the language has no
changed-file mode, scope steps by package or directory.
