#!/usr/bin/env python3
"""claude-project-setup の雛形を生成し、生成したものを検査する。

生成: コアと、選んだモジュールの雛形だけを書き出す。引数で決まる値は置き換え、
      調査や質問で決まる値は {{...}} のまま残す。既存のファイルは上書きしない。
検査: 埋め残し、CLAUDE.md の行数、JSON と frontmatter、rules の対象を確かめる。

例（Windows では python の代わりに py を使う）:
  python scaffold.py --target ../app --name 受注管理 --profile business-system \\
      --modules spec,task,rules --rules database,batch --dry-run
  python scaffold.py --target ../app --check
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = SKILL_ROOT / "assets" / "templates"
REFERENCES = SKILL_ROOT / "references"

PROFILES = ("web-service", "business-system", "standalone-app", "none")
MODULES = ("spec", "task", "rules", "agents", "hooks")
MODES = {
    "approve-each": "都度承認",
    "approve-plan": "計画承認後は自走",
    "autonomous": "自走",
}
MAX_CLAUDE_MD_LINES = 200
MAX_IMPORT_DEPTH = 4
PLACEHOLDER = re.compile(r"\{\{[A-Z][A-Z0-9_]*\}\}")
IGNORED_DIRS = {".git", "node_modules", "vendor", ".venv", "venv", "dist", "target", "__pycache__"}


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


# ---- 生成 ----------------------------------------------------------------


def profile_rules(profile: str) -> dict:
    """プロファイルの「rules の雛形」を {層の名前: 本文} で返す。"""
    if profile == "none":
        return {}
    text = read(REFERENCES / "profiles" / f"{profile}.md")
    found = re.findall(r"### `\.claude/rules/([\w-]+)\.md`\n.*?```markdown\n(.*?)```", text, re.S)
    return dict(found)


def workflow_rules(mode_name: str) -> str:
    text = read(REFERENCES / "workflow-modes.md")
    match = re.search(rf"### {re.escape(mode_name)}\n\n```markdown\n(.*?)```", text, re.S)
    if not match:
        raise SystemExit(f"error: workflow-modes.md に「{mode_name}」の文がありません")
    return match.group(1).strip()


def approval_points(mode_name: str) -> str:
    text = read(REFERENCES / "workflow-modes.md")
    match = re.search(rf"^\| {re.escape(mode_name)} \| ([^|]+) \|", text, re.M)
    if not match:
        raise SystemExit(f"error: workflow-modes.md の表に「{mode_name}」がありません")
    return match.group(1).strip()


def known_values(args) -> dict:
    mode_name = MODES[args.mode]
    values = {
        "DOCS_DIR": args.docs_dir,
        "TODAY": datetime.date.today().isoformat(),
        "PROFILE": "なし（対象外の種別）" if args.profile == "none" else args.profile,
        "MODULES": "・".join(args.modules) or "なし（コアのみ）",
        "WORKFLOW_MODE": mode_name,
        "WORKFLOW_RULES": workflow_rules(mode_name),
        "APPROVAL_POINTS": approval_points(mode_name),
    }
    if args.name:
        values["PROJECT_NAME"] = args.name
    if "spec" in args.modules:
        values["SPEC_LOCATION"] = f"`{args.docs_dir}/spec/`"
    if args.format_runtime:
        values["FORMAT_RUNTIME"] = args.format_runtime
        values["FORMAT_SCRIPT"] = format_script(args)
    return values


def fill(text: str, values: dict) -> str:
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def format_script(args) -> str:
    return "format.mjs" if args.format_runtime == "node" else "format.py"


def build_settings(args, values: dict) -> str:
    settings = json.loads(read(TEMPLATES / "core" / "settings.json"))
    if args.mode == "autonomous":
        commit = "Bash(git commit *)"
        settings["permissions"]["ask"].remove(commit)
        settings["permissions"]["allow"] += ["Bash(git add *)", commit]
    if "hooks" in args.modules:
        sources = []
        if "task" in args.modules:
            sources.append(TEMPLATES / "modules" / "task" / "settings.hooks.json")
        if args.format_runtime:
            sources.append(TEMPLATES / "modules" / "hooks" / "settings.hooks.json")
        for source in sources:
            for event, entries in json.loads(read(source))["hooks"].items():
                settings.setdefault("hooks", {}).setdefault(event, []).extend(entries)
    return fill(json.dumps(settings, ensure_ascii=False, indent=2) + "\n", values)


def plan_files(args) -> dict:
    """{生成先の相対パス: 内容} を返す。"""
    values = known_values(args)
    docs = args.docs_dir
    core = TEMPLATES / "core"
    modules = TEMPLATES / "modules"
    sources = {
        "CLAUDE.md": core / "CLAUDE.md",
        f"{docs}/decisions-log.md": core / "decisions-log.md",
        ".claude/skills/update-docs/SKILL.md": core / "skills" / "update-docs" / "SKILL.md",
    }
    if "spec" in args.modules:
        sources[f"{docs}/spec/README.md"] = modules / "spec" / "README.md"
        sources[".claude/skills/feature-spec/SKILL.md"] = (
            modules / "spec" / "skills" / "feature-spec" / "SKILL.md"
        )
    if "task" in args.modules:
        sources[".claude/skills/task/SKILL.md"] = modules / "task" / "skills" / "task" / "SKILL.md"
    if "agents" in args.modules:
        for name in ("reviewer", "tester"):
            sources[f".claude/agents/{name}.md"] = modules / "agents" / f"{name}.md"
    if args.format_runtime:
        name = format_script(args)
        sources[f".claude/hooks/{name}"] = modules / "hooks" / name

    files = {dst: fill(read(src), values) for dst, src in sources.items()}
    files[".claude/settings.json"] = build_settings(args, values)
    if "rules" in args.modules:
        available = profile_rules(args.profile)
        blank = read(modules / "rules" / "rule.md")
        for name in args.rules:
            files[f".claude/rules/{name}.md"] = available.get(name, blank)
    return files


def generate(args) -> int:
    files = plan_files(args)
    created, overwritten, skipped = [], [], []
    for relative, content in sorted(files.items()):
        path = args.target / relative
        exists = path.exists()
        if exists and not args.force:
            skipped.append(relative)
            continue
        (overwritten if exists else created).append(relative)
        if not args.dry_run:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8", newline="\n")

    suffix = "（予定。まだ書いていません）" if args.dry_run else ""
    print(f"作成 {len(created)} 件{suffix}")
    for relative in created:
        rest = sorted(set(PLACEHOLDER.findall(files[relative])))
        print(f"  + {relative}" + (f"  未記入: {' '.join(rest)}" if rest else ""))
    if overwritten:
        print(f"上書き {len(overwritten)} 件{suffix}")
        for relative in overwritten:
            print(f"  ! {relative}")
    if skipped:
        print(f"既存のため変更なし {len(skipped)} 件（足りない内容は差分で提案する）")
        for relative in skipped:
            print(f"  = {relative}")
    if not args.dry_run:
        print("次: 未記入の {{...}} を references/placeholders.md に従って埋め、--check で確かめる")
    return 0


# ---- 検査 ----------------------------------------------------------------


def split_frontmatter(text: str):
    match = re.match(r"---\r?\n(.*?)\r?\n---(?:\r?\n|$)", text, re.S)
    return match.group(1) if match else None


def frontmatter_problem(block: str):
    """YAML として読めない書き方を探す。PyYAML があればそれを使う。"""
    try:
        import yaml
    except ImportError:
        for line in block.splitlines():
            match = re.match(r"[\w-]+:\s+(.*)$", line)
            if not match:
                continue
            value = match.group(1).strip()
            if value[:1] in ("'", '"', "[", "{", "|", ">"):
                continue
            if ": " in value or value.endswith(":") or value[:1] in ("@", "`", "%", "&", "*", "!"):
                return f"引用符で囲む必要があります: {line.strip()[:60]}"
        return None
    try:
        data = yaml.safe_load(block)
    except yaml.YAMLError as error:
        return "YAML として読めません: " + str(error).splitlines()[0]
    return None if isinstance(data, dict) else "項目がありません"


def rule_paths(block: str) -> list:
    match = re.search(r"^paths:[ \t]*(.*)((?:\n[ \t]*-[ \t]+.*)*)", block, re.M)
    if not match:
        return []
    inline, items = match.groups()
    if inline.strip():
        # {ts,tsx} の中のカンマでは区切らない
        values = re.split(r",(?![^{]*\})", inline.strip().strip("[]"))
    else:
        values = re.findall(r"-[ \t]+(.*)", items)
    return [value.strip().strip("'\"") for value in values if value.strip()]


def glob_regex(pattern: str):
    anchored = pattern.startswith("/") or "/" in pattern
    pattern = pattern.removeprefix("./").lstrip("/")
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif pattern.startswith("**", i):
            out, i = out + ".*", i + 2
        elif pattern[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif pattern[i] == "?":
            out, i = out + "[^/]", i + 1
        elif pattern[i] == "{" and "}" in pattern[i:]:
            end = pattern.index("}", i)
            choices = [re.escape(c).replace(r"\*", "[^/]*") for c in pattern[i + 1:end].split(",")]
            out, i = out + "(?:" + "|".join(choices) + ")", end + 1
        else:
            out, i = out + re.escape(pattern[i]), i + 1
    return re.compile(("" if anchored else "(?:.*/)?") + out + r"\Z")


def project_files(target: Path) -> list:
    try:
        result = subprocess.run(
            ["git", "-C", str(target), "ls-files", "-z", "-co", "--exclude-standard"],
            capture_output=True, check=True,
        )
        return [f for f in result.stdout.decode("utf-8", "replace").split("\0") if f]
    except (OSError, subprocess.CalledProcessError):
        files = []
        for folder, dirs, names in os.walk(target):
            dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
            files += [(Path(folder) / name).relative_to(target).as_posix() for name in names]
        return files


def count_lines(path: Path, depth: int = 0, seen=None) -> int:
    """@path で取り込むファイルも含めた行数を返す。"""
    seen = set() if seen is None else seen
    if path in seen or not path.is_file():
        return 0
    seen.add(path)
    text = read(path)
    total = len(text.splitlines())
    if depth < MAX_IMPORT_DEPTH:
        plain = re.sub(r"```.*?```|`[^`\n]*`", "", text, flags=re.S)
        for name in re.findall(r"(?:^|\s)@([\w./~-]+)", plain):
            total += count_lines((path.parent / name).resolve(), depth + 1, seen)
    return total


def check(args) -> int:
    target = args.target
    errors, warnings = [], []
    claude_dir = target / ".claude"

    def relative(path: Path) -> str:
        return path.relative_to(target).as_posix()

    def find(folder: Path, pattern: str) -> list:
        return sorted(p for p in folder.glob(pattern) if p.is_file()) if folder.is_dir() else []

    skills = find(claude_dir / "skills", "*/SKILL.md")
    agents = find(claude_dir / "agents", "**/*.md")
    rules = find(claude_dir / "rules", "**/*.md")
    settings = claude_dir / "settings.json"
    main = target / "CLAUDE.md"
    documents = []
    for docs in {args.docs_dir, "docs", ".claude/docs"}:
        documents += find(target / docs, "decisions-log.md")
        documents += find(target / docs / "spec", "**/*.md") + find(target / docs / "tasks", "**/*.md")

    targets = [main, settings, *skills, *agents, *rules, *find(claude_dir / "hooks", "*"), *documents]
    for path in dict.fromkeys(p for p in targets if p.is_file()):
        try:
            text = read(path)
        except UnicodeDecodeError:
            warnings.append(f"{relative(path)}: UTF-8 ではないため、確かめていません")
            continue
        for number, line in enumerate(text.splitlines(), 1):
            for name in PLACEHOLDER.findall(line):
                errors.append(f"{relative(path)}:{number}: 埋め残し {name}")

    if main.is_file():
        lines = count_lines(main)
        print(f"CLAUDE.md: {lines} 行（取り込むファイルを含む）")
        if lines > MAX_CLAUDE_MD_LINES:
            errors.append(f"CLAUDE.md: {lines} 行あります（{MAX_CLAUDE_MD_LINES} 行以内にする）")
    else:
        errors.append("CLAUDE.md: ありません")
    if (claude_dir / "CLAUDE.md").is_file() and main.is_file():
        warnings.append(".claude/CLAUDE.md: 直下の CLAUDE.md と両方あります")

    if settings.is_file():
        try:
            json.loads(read(settings))
        except json.JSONDecodeError as error:
            errors.append(f".claude/settings.json:{error.lineno}: JSON として読めません（{error.msg}）")

    for path in skills + agents:
        block = split_frontmatter(read(path))
        if block is None:
            errors.append(f"{relative(path)}: frontmatter がありません")
            continue
        problem = frontmatter_problem(block)
        if problem:
            errors.append(f"{relative(path)}: {problem}")
        for key in ("name", "description"):
            if not re.search(rf"^{key}:\s*\S", block, re.M):
                (errors if path in agents else warnings).append(f"{relative(path)}: {key} がありません")

    files = project_files(target) if rules else []
    for path in rules:
        block = split_frontmatter(read(path))
        paths = rule_paths(block) if block else []
        if not paths:
            warnings.append(f"{relative(path)}: paths がないため、常に読み込まれます")
            continue
        problem = frontmatter_problem(block)
        if problem:
            errors.append(f"{relative(path)}: {problem}")
        for pattern in paths:
            if not PLACEHOLDER.search(pattern) and not any(map(glob_regex(pattern).match, files)):
                warnings.append(f"{relative(path)}: 一致するファイルがありません {pattern}")

    for title, items in (("エラー", errors), ("注意", warnings)):
        if items:
            print(f"{title} {len(items)} 件")
            for item in items:
                print(f"  - {item}")
    if not errors:
        print("検査に通りました" + ("（注意の内容は確かめてください）" if warnings else ""))
    return 1 if errors else 0


# ---- 引数 ----------------------------------------------------------------


def csv(value: str) -> list:
    return list(dict.fromkeys(item.strip() for item in value.split(",") if item.strip()))


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--target", required=True, type=Path, help="対象のリポジトリの直下")
    parser.add_argument("--check", action="store_true", help="生成せず、今あるファイルを検査する")
    parser.add_argument("--docs-dir", default="docs", choices=("docs", ".claude/docs"),
                        help="ドキュメントの置き場所（初期値: docs）")
    parser.add_argument("--name", help="プロジェクト名")
    parser.add_argument("--profile", choices=PROFILES, help="種別。生成するときは必須")
    parser.add_argument("--modules", type=csv, default=[], metavar="A,B", help="、".join(MODULES))
    parser.add_argument("--rules", type=csv, default=[], metavar="A,B",
                        help="作る層の名前。プロファイルにない名前は空の雛形になる")
    parser.add_argument("--mode", choices=MODES, default="approve-plan",
                        help="実装の進め方: " + "、".join(f"{k}={v}" for k, v in MODES.items()))
    parser.add_argument("--format-runtime", choices=("node", "python", "py"),
                        help="自動整形の hook を動かすコマンド（hooks モジュールで使う）")
    parser.add_argument("--dry-run", action="store_true", help="書き込まず、予定だけを表示する")
    parser.add_argument("--force", action="store_true",
                        help="既存のファイルを上書きする（利用者が明示的に求めたときだけ使う）")
    args = parser.parse_args(argv)

    args.target = args.target.resolve()
    if not args.target.is_dir():
        parser.error(f"--target のフォルダがありません: {args.target}")
    if args.check:
        return args
    if not args.profile:
        parser.error("--profile を指定してください")
    unknown = [m for m in args.modules if m not in MODULES]
    if unknown:
        parser.error(f"知らないモジュールです: {', '.join(unknown)}（{', '.join(MODULES)}）")
    if ("rules" in args.modules) != bool(args.rules):
        layers = ", ".join(profile_rules(args.profile)) or "なし"
        parser.error(f"rules モジュールと --rules は一緒に指定してください（{args.profile} の雛形: {layers}）")
    if any(not re.fullmatch(r"[\w-]+", name) for name in args.rules):
        parser.error("--rules の名前には、文字・数字・ハイフンだけを使ってください")
    if args.format_runtime and "hooks" not in args.modules:
        parser.error("--format-runtime は hooks モジュールと一緒に指定してください")
    if "hooks" in args.modules and not (args.format_runtime or "task" in args.modules):
        parser.error("hooks モジュールには、--format-runtime か task モジュールが必要です")
    return args


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = parse_args()
    return check(args) if args.check else generate(args)


if __name__ == "__main__":
    sys.exit(main())
