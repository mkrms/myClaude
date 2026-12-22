# モジュール: hooks

必ず実行させたいことを、Claude の判断に任せず `.claude/settings.json` の `hooks` で行う。

## 採用の条件

| hook | 採用する | 見送る |
|---|---|---|
| 自動整形（PostToolUse） | フォーマッタが設定済みで、既存のコードにも適用されている | フォーマッタがない。既存のコードが未整形で、編集のたびに関係のない差分が出る |
| 未完了タスクの表示（SessionStart） | task モジュールを採用している | task モジュールがない |

新しくフォーマッタを導入する提案は、このモジュールでは行わない。
未完了タスクの表示は `modules/task.md` に従う。

## 自動整形の作り方

| 雛形（`assets/templates/modules/hooks/`） | 生成先 |
|---|---|
| `format.mjs` または `format.py` | `.claude/hooks/` の同じ名前 |
| `settings.hooks.json` | `.claude/settings.json` の `hooks` に加える |

1. 開発する人の環境に必ずある方を選ぶ。Node.js のプロジェクトは `format.mjs`、Python のプロジェクトは `format.py`。どちらもない PHP・.NET・Java などでは、そのプロジェクトの言語で同じ処理を書くか、採用を見送る。
2. 整形コマンドを `{{FORMAT_ARGV}}` に、1 語ずつ引用符で囲んで書く。ファイルのパスは末尾に渡される。

| フォーマッタ | `{{FORMAT_EXTENSIONS}}` | `{{FORMAT_ARGV}}` |
|---|---|---|
| Prettier | `".ts", ".tsx", ".js", ".css"` | `"node", "node_modules/prettier/bin/prettier.cjs", "--write"` |
| Biome | `".ts", ".tsx", ".js"` | `"node", "node_modules/@biomejs/biome/bin/biome", "format", "--write"` |
| Ruff | `".py"` | `"ruff", "format"`（uv を使うなら `"uv", "run", "ruff", "format"`） |

3. `settings.json` に加える。既存の `hooks` は残し、同じイベントがあれば配列に足す。
4. 整形が必要なファイルを 1 つ用意して実際に動かし、整形されることと、対象外のファイルが変わらないことを確かめてから報告する。

## 注意

- `npx` や `node_modules/.bin/` のコマンドは、Windows ではシェルなしで起動できない。上の表のように `node` で本体を直接実行する。
- Windows の `python3` は Microsoft Store の案内が開くだけのことがある。`{{FORMAT_RUNTIME}}` は、実際に動く `python` か `py` を確かめて選ぶ。uv のプロジェクトでは `"command": "uv"`、`"args": ["run", "python", "${CLAUDE_PROJECT_DIR}/.claude/hooks/format.py"]` に直すと、OS の違いを避けられる。チームで OS が混ざっていて同じ名前で動かなければ、採用を見送る。
- `Edit` と `Write` での変更にだけ働く。Bash でファイルを書き換えたときは動かない。
- 編集のたびに実行されるため、1〜2 秒で終わる、変更したファイルだけの処理にする。全体のテストや lint は入れない。
- hook は利用者の権限で自動的に実行される。内容を利用者に示してから加える。
