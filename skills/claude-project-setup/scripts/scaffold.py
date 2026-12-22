#!/usr/bin/env python3
"""
claude-project-setup の骨格生成スクリプト。

.claude/ の固定ディレクトリ構造を作り、assets/templates/ の雛形をコピーする。
プレースホルダ（{{...}}）は**置換しない**。コピー後に各ファイルを編集して
プロジェクトに合わせて埋める運用を前提とする（中身の適応は人/モデルの判断に委ねる）。

使い方:
    python scaffold.py --target <project-root> [--slug <project-slug>] [--force]

- <project-root> 直下に CLAUDE.md と .claude/ を作る。
- --slug を渡すと docs/<slug>-inventory.md のファイル名にだけ反映する（中身は未置換）。
- 既存ファイルは上書きしない（--force で上書き）。スキップしたファイルは一覧表示する。
"""
import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.normpath(os.path.join(HERE, "..", "assets", "templates"))

# (テンプレート相対パス, 出力相対パス) のマッピング。
# 出力パスの "INVENTORY" は --slug で置き換える。
FILE_MAP = [
    ("root-CLAUDE.md", "CLAUDE.md"),
    ("claude-CLAUDE.md", ".claude/CLAUDE.md"),
    ("agents/designer.md", ".claude/agents/designer.md"),
    ("agents/implementer.md", ".claude/agents/implementer.md"),
    ("agents/code-reviewer.md", ".claude/agents/code-reviewer.md"),
    ("agents/tester.md", ".claude/agents/tester.md"),
    ("docs/decisions-log.md", ".claude/docs/decisions-log.md"),
    ("docs/inventory.md", ".claude/docs/INVENTORY-inventory.md"),
    ("spec/feature/README.md", ".claude/spec/feature/README.md"),
    ("spec/quality/testing-and-review.md", ".claude/spec/quality/testing-and-review.md"),
    ("skills/update-docs/SKILL.md", ".claude/skills/update-docs/SKILL.md"),
    ("skills/feature-spec/SKILL.md", ".claude/skills/feature-spec/SKILL.md"),
    ("settings.local.json", ".claude/settings.local.json"),
]

# 雛形ファイルを持たない空ディレクトリ（.gitkeep を置く）
EMPTY_DIRS = [
    ".claude/spec/infra",
    ".claude/spec/design",
]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", required=True, help="プロジェクトルート")
    ap.add_argument("--slug", default="project", help="docs/<slug>-inventory.md のスラッグ")
    ap.add_argument("--force", action="store_true", help="既存ファイルを上書きする")
    args = ap.parse_args()

    target = os.path.abspath(args.target)
    if not os.path.isdir(target):
        print(f"error: target が存在しません: {target}", file=sys.stderr)
        return 1

    created, skipped = [], []
    for src_rel, dst_rel in FILE_MAP:
        dst_rel = dst_rel.replace("INVENTORY", args.slug)
        src = os.path.join(TEMPLATES, src_rel)
        dst = os.path.join(target, dst_rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.exists(dst) and not args.force:
            skipped.append(dst_rel)
            continue
        shutil.copyfile(src, dst)
        created.append(dst_rel)

    for d in EMPTY_DIRS:
        full = os.path.join(target, d)
        os.makedirs(full, exist_ok=True)
        keep = os.path.join(full, ".gitkeep")
        if not os.path.exists(keep):
            open(keep, "w").close()
            created.append(os.path.join(d, ".gitkeep"))

    print("=== 作成 ===")
    for f in created:
        print(f"  + {f}")
    if skipped:
        print("=== スキップ（既存・--force で上書き可）===")
        for f in skipped:
            print(f"  = {f}")
    print(f"\n完了: {len(created)} 作成 / {len(skipped)} スキップ")
    print("次の手順: 各ファイルの {{...}} プレースホルダをプロジェクトに合わせて埋める。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
