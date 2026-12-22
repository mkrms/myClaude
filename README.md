# myClaude

Claude Code で使う自作スキルを管理するリポジトリです。今は `claude-project-setup` が入っています。

## claude-project-setup

開発リポジトリを調べ、種別と規模に合わせて、Claude Code の開発基盤（`CLAUDE.md`、権限設定、意思決定ログなど）を作るスキルです。新規のリポジトリにも、既存のリポジトリにも使えます。

対象は、業務システム、Web サービス、スタンドアローン型アプリ（デスクトップ、CLI など）です。ゲームやライブラリ単体は対象外で、希望があれば下の「コア」だけを作ります。

### インストール

リポジトリを取得し、`~/.claude/skills/` からスキルのフォルダをリンクで参照します。リンクにすると、`git pull` した内容がそのまま反映されます。

```bash
git clone https://github.com/mkrms/myClaude.git
```

Windows（PowerShell。管理者として実行するか、開発者モードを有効にする）:

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills"
New-Item -ItemType SymbolicLink -Path "$HOME\.claude\skills\claude-project-setup" -Target "<myClaude の場所>\skills\claude-project-setup"
```

macOS / Linux:

```bash
mkdir -p ~/.claude/skills
ln -s "<myClaude の場所>/skills/claude-project-setup" ~/.claude/skills/claude-project-setup
```

同じ名前のフォルダがすでにある場合は、先に別の場所へ移してください。
雛形の生成と検査には Python 3.10 以降を使います。ない場合は、Claude が雛形を読んで直接書きます。

### 使い方

セットアップしたいリポジトリで Claude Code を起動し、次のように頼みます。

```
Claude Code の初期セットアップをして
```

`/claude-project-setup` と入力しても始められます。進み方は次のとおりです。

1. **調査**: 構成、コマンド、規約、既存の設定を読む。ファイルは変えない
2. **構成の提案**: 種別と規模から、入れるものと見送るものを示す
3. **まとめて質問**: 構成、文書の置き場所、実装の進め方などを 1 回で聞く
4. **生成**: 回答を待ってから、選んだものだけを書く
5. **検証**: 埋め残し、`CLAUDE.md` の行数、設定の形式などを確かめる
6. **報告**: 結果とコミット文の案を示す。了承するまでコミットしない

既存のファイルは上書きせず、足りない内容を差分で提案します。`AGENTS.md` や `.cursor/rules/` があれば、元のファイルを変えずに取り込みます。

### 作られるもの

**コア（必ず作る）**

- `CLAUDE.md`: 概要、コマンド、規約、運用ルール（200 行以内）
- `docs/decisions-log.md`: 意思決定ログ
- `.claude/settings.json`: 共有する権限設定
- `update-docs` スキル: 変更に合わせて文書を更新する

**モジュール（必要なものだけ選ぶ）**

| モジュール | 内容 | 向いている場合 |
|---|---|---|
| spec | 仕様書と `feature-spec` スキル | 実装前に合意する要件が多い |
| task | タスクのファイルと `/task` スキル | 数週間以上、複数のセッションで進める |
| rules | 層ごとの規約（該当するファイルを扱うときだけ読み込む） | フロント・API・DB などで規約が違う |
| agents | 検証役の `reviewer` と `tester` | テストやレビューを並行して回したい |
| hooks | 編集後の自動整形、未完了タスクの表示 | フォーマッタを設定済み、または task を使う |

**プロファイル（種別ごとの違い）**: `web-service`、`business-system`、`standalone-app` の 3 種。標準コマンド、rules の雛形、仕様書の分類を持ちます。

**実装の進め方**: どこで承認が必要かを次の 3 つから選び、`CLAUDE.md` と権限設定に反映します。

| 進め方 | 承認が必要なところ |
|---|---|
| 都度承認 | 設計、実装の着手、コミット、push |
| 計画承認後は自走（推奨） | 設計・作業計画、コミット、push |
| 自走 | push や削除など、取り消しにくい操作だけ |

## リポジトリの構成

```
docs/decisions-log.md          … このリポジトリの意思決定ログ
skills/claude-project-setup/
├─ SKILL.md                    … 手順と判断の基準
├─ references/                 … モジュール、プロファイル、進め方、プレースホルダの説明
├─ assets/templates/           … コアとモジュールの雛形
├─ scripts/scaffold.py         … 雛形の生成と検査
└─ evals/                      … 動作の検証シナリオ
```

## スキルを変えるとき

`skills/claude-project-setup/` で次を実行します（macOS / Linux では `py` を `python3` に読み替える）。

```bash
# scaffold.py のテスト（数秒）
py -m unittest discover -s scripts

# Claude Code で実際に動かす検証（Claude の利用量を消費する）
py evals/run.py --out <まだないフォルダ> --skill .
```

検証の詳しい説明とこれまでの結果は [evals/README.md](skills/claude-project-setup/evals/README.md) にあります。設計の判断を変えるときは、[意思決定ログ](docs/decisions-log.md) に新しい決定を追加します。
