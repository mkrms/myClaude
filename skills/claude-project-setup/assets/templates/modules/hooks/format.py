"""Claude が編集したファイルだけを整形する PostToolUse hook。

整形に失敗しても編集は止めず、理由を Claude に伝える。
"""

import json
import os
import subprocess
import sys
from pathlib import Path

# 拡張子ごとの整形コマンド。ファイルのパスは末尾に渡される。
FORMATTERS = [
    (({{FORMAT_EXTENSIONS}},), [{{FORMAT_ARGV}}]),
]


def main() -> int:
    sys.stderr.reconfigure(encoding="utf-8")
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    target = data.get("tool_input", {}).get("file_path")
    if not target:
        return 0

    root = Path(os.environ.get("CLAUDE_PROJECT_DIR", ".")).resolve()
    file = (root / target).resolve()
    if not file.is_relative_to(root) or not file.exists():
        return 0

    command = next((cmd for exts, cmd in FORMATTERS if file.suffix in exts), None)
    if command is None:
        return 0

    try:
        result = subprocess.run(
            [*command, str(file)],
            check=False,
            cwd=root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError as error:
        reason = str(error)
    else:
        if result.returncode == 0:
            return 0
        reason = (result.stderr or result.stdout).strip()
    message = f"自動整形に失敗しました: {file.relative_to(root)}\n{reason[:1000]}"
    print(message, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
