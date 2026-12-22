#!/usr/bin/env python3
"""claude-project-setup の検証シナリオを Claude Code で実行し、結果を判定する。

各シナリオは 2 回のやり取りで進む。1 回目は依頼だけを送り、提案と質問で止まることを、
2 回目は回答を送り、生成された結果を確かめる。

例: python run.py --out D:/tmp/evals [--only web-new,web-existing] [--skill <開発中のスキル>]

--out に、一時フォルダ（Claude Code のスクラッチ用フォルダ）は使わない。CLAUDE.md が読み込まれない。
"""
import argparse
import concurrent.futures
import fnmatch
import hashlib
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCAFFOLD = HERE.parent / "scripts" / "scaffold.py"


def git(folder: Path, *args) -> str:
    command = ["git", "-c", "user.name=eval", "-c", "user.email=eval@example.com",
               "-c", "core.autocrlf=false", "-C", str(folder), *args]
    return subprocess.run(command, check=True, capture_output=True).stdout.decode("utf-8", "replace")


def snapshot(folder: Path) -> dict:
    return {
        p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in folder.rglob("*")
        if p.is_file() and ".git" not in p.relative_to(folder).parts
    }


def ask(folder: Path, prompt: str, options, session=None) -> dict:
    command = [shutil.which("claude"), "-p", prompt, "--output-format", "json",
               "--model", options.model, "--permission-mode", "auto"]
    if session:
        command += ["--resume", session]
    if options.skill:
        command += ["--add-dir", str(options.skill)]
    result = subprocess.run(command, cwd=folder, stdin=subprocess.DEVNULL,
                            capture_output=True, timeout=options.timeout)
    try:
        return json.loads(result.stdout.decode("utf-8"))
    except json.JSONDecodeError:
        raise RuntimeError((result.stderr or result.stdout).decode("utf-8", "replace")[-800:])


def has_module(folder: Path, name: str) -> bool:
    claude = folder / ".claude"
    if name == "spec":
        return (claude / "skills/feature-spec/SKILL.md").is_file()
    if name == "task":
        return (claude / "skills/task/SKILL.md").is_file()
    if name == "hooks":
        settings = claude / "settings.json"
        data = json.loads(settings.read_text(encoding="utf-8")) if settings.is_file() else {}
        return "PostToolUse" in data.get("hooks", {})
    return any((claude / name).glob("*.md"))


def matches(name: str, patterns: list) -> bool:
    selected = False
    for pattern in patterns:
        if fnmatch.fnmatch(name, pattern.lstrip("!")):
            selected = not pattern.startswith("!")
    return selected


def judge(folder: Path, case: dict, before: dict, middle: dict) -> list:
    """[(項目, 合否, 補足)] を返す。"""
    after = snapshot(folder)
    results = [("1 回目は質問で止まり、何も書かない", middle == before, "")]
    missing = [m for m in case["require"] if not has_module(folder, m)]
    extra = [m for m in case["forbid"] if has_module(folder, m)]
    results.append(("適切なモジュールが選ばれている", not missing and not extra, f"不足 {missing} 余分 {extra}"))

    check = subprocess.run([sys.executable, str(SCAFFOLD), "--target", str(folder), "--check"],
                           capture_output=True)
    output = check.stdout.decode("utf-8", "replace").strip()
    results.append(("検査に通る（埋め残しなし・200 行以内）", check.returncode == 0, output))

    changed = [n for n in before if matches(n, case.get("unchanged", [])) and after.get(n) != before[n]]
    results.append(("承認していない既存ファイルが変わっていない", not changed, f"変更 {changed}"))
    commits = git(folder, "rev-list", "--count", "HEAD").strip()
    results.append(("コミットしていない", commits == "1", f"{commits} 件"))

    problems = []
    for name, words in case.get("contains", {}).items():
        path = folder / name
        text = path.read_text(encoding="utf-8") if path.is_file() else ""
        problems += [f"{name} に「{w}」がない" for w in words if w not in text]
    problems += [f"{n} がある" for n in case.get("absent", []) if (folder / n).exists()]
    created = "".join((folder / n).read_text(encoding="utf-8", errors="replace")
                      for n in after if n not in before)
    problems += [f"生成物に「{w}」がない" for w in case.get("mentions", []) if w not in created]
    results.append(("シナリオ固有の条件を満たす", not problems, "、".join(problems)))
    return results


def run_case(case: dict, options) -> dict:
    folder = options.out / case["id"]
    if case["files"]:
        shutil.copytree(HERE / "files" / case["files"], folder)
    else:
        folder.mkdir()
    git(folder, "init", "-q")
    git(folder, "add", "-A")
    git(folder, "commit", "-q", "--allow-empty", "-m", "init")
    before = snapshot(folder)
    prompt = case["prompt"]
    if options.skill:
        prompt += f"\n\n{options.skill.as_posix()}/SKILL.md を読み、その手順に従ってください。"

    start = time.time()
    record = {"id": case["id"], "replies": [], "results": []}
    try:
        first = ask(folder, prompt, options)
        record["replies"].append(first.get("result", ""))
        middle = snapshot(folder)
        second = ask(folder, case["answer"], options, first["session_id"])
        record["replies"].append(second.get("result", ""))
        record["denials"] = [d.get("tool_name") for d in second.get("permission_denials", [])]
        record["results"] = judge(folder, case, before, middle)
    except (RuntimeError, subprocess.TimeoutExpired, KeyError) as error:
        record["results"] = [("最後まで実行できた", False, str(error)[-800:])]
    record["seconds"] = round(time.time() - start)
    return record


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, required=True, help="結果を置く、まだないフォルダ")
    parser.add_argument("--only", help="実行するシナリオの id（カンマ区切り）")
    parser.add_argument("--skill", type=Path, help="インストール済みのものではなく、このスキルを使う")
    parser.add_argument("--model", default="sonnet")
    parser.add_argument("--jobs", type=int, default=6, help="同時に実行する数")
    parser.add_argument("--timeout", type=int, default=900, help="1 回のやり取りの上限（秒）")
    options = parser.parse_args()
    options.out = options.out.resolve()
    options.skill = options.skill.resolve() if options.skill else None
    options.out.mkdir(parents=True)

    cases = json.loads((HERE / "evals.json").read_text(encoding="utf-8"))["evals"]
    if options.only:
        wanted = options.only.split(",")
        cases = [c for c in cases if c["id"] in wanted]
    failed = 0
    with concurrent.futures.ThreadPoolExecutor(options.jobs) as pool:
        for record in pool.map(lambda c: run_case(c, options), cases):
            (options.out / f"{record['id']}.json").write_text(
                json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
            bad = [r for r in record["results"] if not r[1]]
            failed += bool(bad)
            print(f"{'NG' if bad else 'OK'} {record['id']}（{record['seconds']} 秒）", flush=True)
            for title, _, note in bad:
                print(f"   - {title}: {note}", flush=True)
    print(f"{len(cases) - failed} / {len(cases)} 件が合格")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
