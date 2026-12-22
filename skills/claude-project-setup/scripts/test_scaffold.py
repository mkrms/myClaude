"""scaffold.py のテスト。実行: python -m unittest discover -s scripts（スキルのフォルダで）"""
import contextlib
import io
import json
import re
import tempfile
import unittest
from pathlib import Path

import scaffold


class ScaffoldTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()

    def run_cli(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            try:
                args = scaffold.parse_args(["--target", str(self.root), *argv])
                code = scaffold.check(args) if args.check else scaffold.generate(args)
            except SystemExit as error:
                code = error.code
        return code, out.getvalue()

    def files(self):
        return {p.relative_to(self.root).as_posix() for p in self.root.rglob("*") if p.is_file()}

    def fill_all(self):
        for path in self.root.rglob("*"):
            if path.is_file():
                text = path.read_text(encoding="utf-8")
                path.write_text(scaffold.PLACEHOLDER.sub("sample", text), encoding="utf-8")

    CORE = {"CLAUDE.md", "docs/decisions-log.md", ".claude/settings.json",
            ".claude/skills/update-docs/SKILL.md"}

    def test_core_only(self):
        self.assertEqual(self.run_cli("--profile", "none")[0], 0)
        self.assertEqual(self.files(), self.CORE)

    def test_selected_modules_only(self):
        code, _ = self.run_cli("--profile", "web-service", "--modules", "spec,rules", "--rules", "api,jobs")
        self.assertEqual(code, 0)
        self.assertEqual(self.files() - self.CORE, {
            "docs/spec/README.md", ".claude/skills/feature-spec/SKILL.md",
            ".claude/rules/api.md", ".claude/rules/jobs.md"})
        self.assertIn("src/server/", (self.root / ".claude/rules/api.md").read_text(encoding="utf-8"))
        self.assertIn("{{RULE_PATHS}}", (self.root / ".claude/rules/jobs.md").read_text(encoding="utf-8"))

    def test_docs_dir(self):
        self.run_cli("--profile", "web-service", "--modules", "spec,task,hooks", "--docs-dir", ".claude/docs")
        self.assertIn(".claude/docs/spec/README.md", self.files())
        self.assertFalse((self.root / "docs").exists())
        for path in self.root.rglob("*"):
            if path.is_file():
                text = path.read_text(encoding="utf-8")
                self.assertIsNone(re.search(r"(?<!\.claude/)\bdocs/(spec|tasks|decisions)", text), path)

    def test_every_profile_layer_and_mode_passes_check(self):
        for profile in scaffold.PROFILES[:3]:
            for mode in scaffold.MODES:
                with self.subTest(profile=profile, mode=mode), tempfile.TemporaryDirectory() as folder:
                    self.root = Path(folder).resolve()
                    layers = ",".join(scaffold.profile_rules(profile))
                    self.assertTrue(layers)
                    code, out = self.run_cli(
                        "--profile", profile, "--name", "受注管理", "--mode", mode, "--rules", layers,
                        "--modules", "spec,task,rules,agents,hooks", "--format-runtime", "node")
                    self.assertEqual(code, 0, out)
                    self.fill_all()
                    code, out = self.run_cli("--check")
                    self.assertEqual(code, 0, out)

    def test_settings_follow_mode_and_hooks(self):
        self.run_cli("--profile", "none", "--mode", "autonomous", "--modules", "task,hooks",
                     "--format-runtime", "py")
        data = json.loads((self.root / ".claude/settings.json").read_text(encoding="utf-8"))
        self.assertIn("Bash(git commit *)", data["permissions"]["allow"])
        self.assertEqual(data["permissions"]["ask"], ["Bash(git push *)"])
        self.assertEqual(set(data["hooks"]), {"SessionStart", "PostToolUse"})
        self.assertIn(".claude/hooks/format.py", self.files())

    def test_existing_files_are_kept_without_force(self):
        (self.root / "CLAUDE.md").write_text("既存", encoding="utf-8")
        _, out = self.run_cli("--profile", "none")
        self.assertIn("= CLAUDE.md", out)
        self.assertEqual((self.root / "CLAUDE.md").read_text(encoding="utf-8"), "既存")
        self.run_cli("--profile", "none", "--force")
        self.assertNotEqual((self.root / "CLAUDE.md").read_text(encoding="utf-8"), "既存")

    def test_dry_run_writes_nothing(self):
        code, out = self.run_cli("--profile", "none", "--dry-run")
        self.assertEqual((code, self.files()), (0, set()))
        self.assertIn("CLAUDE.md", out)

    def test_invalid_combinations(self):
        for argv in (["--modules", "spec"], ["--profile", "none", "--modules", "nope"],
                     ["--profile", "web-service", "--modules", "rules"],
                     ["--profile", "web-service", "--rules", "api"],
                     ["--profile", "web-service", "--modules", "rules", "--rules", "../x"],
                     ["--profile", "none", "--modules", "hooks"],
                     ["--profile", "none", "--format-runtime", "node"]):
            with self.subTest(argv=argv):
                self.assertEqual(self.run_cli(*argv)[0], 2)
        self.assertEqual(self.files(), set())

    def test_check_reports_problems(self):
        self.run_cli("--profile", "none")
        code, out = self.run_cli("--check")
        self.assertEqual(code, 1)
        self.assertIn("埋め残し {{PROJECT_NAME}}", out)

        self.fill_all()
        (self.root / "AGENTS.md").write_text("x\n" * 150, encoding="utf-8")
        with (self.root / "CLAUDE.md").open("a", encoding="utf-8") as file:
            file.write("\n@AGENTS.md\n")
        (self.root / ".claude/settings.json").write_text("{,}", encoding="utf-8")
        rules = self.root / ".claude/rules"
        rules.mkdir()
        (rules / "a.md").write_text('---\npaths:\n  - "nothing/**/*.ts"\n---\n', encoding="utf-8")
        (rules / "b.md").write_text("# 常に読む\n", encoding="utf-8")
        code, out = self.run_cli("--check")
        self.assertEqual(code, 1)
        for text in ("200 行以内", "JSON として読めません", "nothing/**/*.ts", "b.md: paths がない"):
            self.assertIn(text, out)

    def test_check_ignores_other_template_syntax(self):
        self.run_cli("--profile", "none")
        self.fill_all()
        with (self.root / "CLAUDE.md").open("a", encoding="utf-8") as file:
            file.write("\n- Blade では `{{ $name }}`、Vue では `{{ name }}` と書く。\n")
        self.assertEqual(self.run_cli("--check")[0], 0)

    def test_globs(self):
        cases = [("src/**/*.{ts,tsx}", "src/a/b.tsx", True), ("src/**/*.ts", "src/a.ts", True),
                 ("src/*.ts", "src/a/b.ts", False), ("*.md", "a/b.md", True), ("/*.md", "a/b.md", False),
                 ("electron-builder.*", "electron-builder.yml", True), ("src/**", "lib/a", False)]
        for pattern, name, expected in cases:
            with self.subTest(pattern=pattern, name=name):
                self.assertEqual(bool(scaffold.glob_regex(pattern).match(name)), expected)
        self.assertEqual(scaffold.rule_paths("paths: src/**/*.{ts,tsx}, lib/*.ts"),
                         ["src/**/*.{ts,tsx}", "lib/*.ts"])


if __name__ == "__main__":
    unittest.main()
