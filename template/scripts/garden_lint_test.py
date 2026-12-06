"""Tests for scripts/garden-lint. Run: python3 -m unittest discover -s scripts -p '*_test.py'"""

import importlib.machinery
import importlib.util
import unittest
from pathlib import Path

_path = Path(__file__).with_name("garden-lint")
_loader = importlib.machinery.SourceFileLoader("garden_lint", str(_path))
_spec = importlib.util.spec_from_loader("garden_lint", _loader)
gl = importlib.util.module_from_spec(_spec)
_loader.exec_module(gl)


def rules(path: str, text: str) -> list[str]:
    return [rule for _, rule, _ in gl.lint_text(path, text)]


class SuppressionReason(unittest.TestCase):
    def test_flags_bare_suppressions(self):
        for line in [
            "// @ts-ignore",
            "// eslint-disable-next-line no-console",
            "x = 1  # type: ignore",
            "import os  # noqa: F401",
            "#[allow(dead_code)]",
            "if err != nil { //nolint",
        ]:
            with self.subTest(line=line):
                self.assertEqual(rules("src/a.ts", line), ["require-suppression-reason"])

    def test_accepts_reasons(self):
        for text in [
            "// eslint-disable-next-line no-console -- CLI output is the product",
            "// @ts-expect-error -- upstream types omit this overload",
            '#[expect(clippy::too_many_arguments, reason = "mirrors the C API")]',
            "// biome-ignore lint/style/noNonNullAssertion: checked above",
            "# reason: the vendored module has no stubs\nimport legacy  # type: ignore",
        ]:
            with self.subTest(text=text):
                self.assertEqual(rules("src/a.ts", text), [])


class Skips(unittest.TestCase):
    def test_flags_skip_without_quarantine(self):
        for line in ["it.skip('works', () => {})", "@pytest.mark.skip", "#[ignore]", "xit('a', f)"]:
            with self.subTest(line=line):
                self.assertEqual(rules("src/a.test.ts", line), ["no-unreasoned-skip"])

    def test_accepts_quarantine(self):
        text = "// quarantine: #12 flaky on CI runners\nit.skip('works', () => {})"
        self.assertEqual(rules("src/a.test.ts", text), [])

    def test_accepts_a_conditional_skip_with_a_reason(self):
        line = "test.skip(!process.env.FIXTURE, 'Needs the local integration stack')"
        self.assertEqual(rules("e2e/a.spec.ts", line), [])
        self.assertEqual(rules("e2e/a.spec.ts", "test.skip('works', () => {})"), ["no-unreasoned-skip"])

    def test_quarantine_needs_a_reason(self):
        text = "// quarantine: #12\nit.skip('works', () => {})"
        self.assertEqual(rules("src/a.test.ts", text), ["no-unreasoned-skip"])


class Focus(unittest.TestCase):
    def test_flags_only_everywhere(self):
        self.assertEqual(rules("src/a.ts", "describe.only('x', f)"), ["no-focused-test"])

    def test_flags_chained_only(self):
        self.assertEqual(rules("src/a.test.ts", "test.only.each(rows)('x', f)"), ["no-focused-test"])
        self.assertEqual(rules("src/a.test.ts", "test.describe.only('x', f)"), ["no-focused-test"])

    def test_fit_only_in_test_files(self):
        self.assertEqual(rules("src/a.test.ts", "fit('x', f)"), ["no-focused-test"])
        self.assertEqual(rules("src/model.py", "fit(data)"), [])
        self.assertEqual(rules("tests/model_test.py", "fit(data)"), [])


class DocSize(unittest.TestCase):
    def test_a_doc_over_20_kb_is_too_big_whatever_its_size(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d:
            for name, size in (("ok.md", 20_000), ("big.md", 20_001), ("huge.md", 3_000_000)):
                (Path(d) / name).write_bytes(b"x" * size)
            self.assertEqual([gl.doc_bytes(Path(d), n, False) > gl.DOC_MAX_BYTES for n in ("ok.md", "big.md", "huge.md")],
                             [False, True, True])


class AreaMap(unittest.TestCase):
    AGENTS = """# Repo

## Areas

| Area | Docs and skills | Code and commands |
|---|---|---|
| email: what we send | `docs/email.md` | `apps/api/`, `scripts/email-preview` |
| repo | this file, `.agents/skills/garden/` | `scripts/check`, `tools/menu.mts`, `e2e/` |

## Next
"""

    def missing(self, tracked: list[str]) -> list[str]:
        return [m.split()[0] for _, _, m in gl.lint_areas(self.AGENTS, tracked)]

    def test_reads_each_rows_paths(self):
        self.assertEqual(gl.area_rows(self.AGENTS)["email"], ["docs/email.md", "apps/api/", "scripts/email-preview"])

    def test_flags_units_on_no_row(self):
        tracked = ["apps/web/src/a.ts", "packages/x/src/a.ts", ".agents/skills/prove/SKILL.md", "docs/new.md",
                   "deploy/a.json", "tools/card/build.py", ".github/ci.yml", "apps/README.md"]
        self.assertEqual(self.missing(tracked), [".agents/skills/prove", "apps/web", "deploy", "docs/new.md", "packages/x", "tools/card"])

    def test_a_command_and_its_tools_file_share_a_stem(self):
        tracked = ["apps/api/src/a.ts", "scripts/email-preview", "tools/email-preview.mts", "scripts/check", "scripts/check.steps",
                   "scripts/check_test.py", "tools/menu-photos.mts", "e2e/a.spec.ts", "docs/README.md", ".agents/skills/garden/SKILL.md", "README.md"]
        self.assertEqual(self.missing(tracked), [])

    def test_a_listed_folder_does_not_cover_a_longer_name(self):
        self.assertEqual(self.missing(["apps/api2/a.ts", "apps/api/a.ts"]), ["apps/api2"])

    def test_no_areas_table_means_no_findings(self):
        self.assertEqual(gl.lint_areas("# Repo\n\n## Setup\n", ["tools/card/a.py"]), [])


class Ignores(unittest.TestCase):
    def test_markdown_and_vendored_paths_are_ignored(self):
        patterns = gl.DEFAULT_IGNORE
        self.assertTrue(gl.ignored("docs/guide.md", patterns))
        self.assertTrue(gl.ignored("vendor/lib/x.js", patterns))
        self.assertFalse(gl.ignored("src/x.ts", patterns))


if __name__ == "__main__":
    unittest.main()
