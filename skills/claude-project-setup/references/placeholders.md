# プレースホルダ一覧

`assets/templates/` の雛形にある `{{...}}` を、調査結果と回答で置き換える。

## 置き換えの決まり

- 当てはまらない項目は、行や節ごと削除する。空欄や「なし」の行を残さない。
- 当てはまるが決まっていない項目は「未定」と書き、報告に含める。
- `settings.json` に「未定」は書かない。コマンドが分からなければ、その行を削除する。
- 置き換えたあとに `{{` が残っていないことを確かめる。

## 共通

| プレースホルダ | 内容 | 例 |
|---|---|---|
| `{{PROJECT_NAME}}` | プロジェクト名 | `受発注管理システム` |
| `{{DOCS_DIR}}` | ドキュメントの置き場所。末尾に `/` を付けない | `docs`、`.claude/docs` |
| `{{TODAY}}` | セットアップした日（絶対日付） | `2026-01-15` |

## CLAUDE.md

| プレースホルダ | 内容 | 例 |
|---|---|---|
| `{{PROJECT_SUMMARY}}` | 何をするものかを 1〜3 行で | `取引先からの注文を受け付け、在庫の引き当てと出荷指示までを行う。` |
| `{{USERS_AND_PURPOSE}}` | 誰が何のために使うか | `営業事務が、注文の入力と進み具合の確認に使う` |
| `{{TECH_STACK}}` | 主な言語・フレームワーク・DB と版 | `PHP 8.3 / Laravel 11 / MySQL 8.0` |
| `{{SETUP_COMMAND}}` | 初回の準備 | `composer install` |
| `{{RUN_COMMAND}}` | 開発時の起動 | `npm run dev` |
| `{{BUILD_COMMAND}}` | ビルド | `npm run build` |
| `{{TEST_COMMAND}}` | 全体のテスト | `npm test` |
| `{{TEST_SINGLE_COMMAND}}` | 1 件だけのテスト | `npm test -- path/to/file.test.ts` |
| `{{LINT_COMMAND}}` | lint や型チェック | `npm run lint` |
| `{{FORMAT_COMMAND}}` | フォーマット | `npm run format` |
| `{{COMMAND_NOTES}}` | 実行の前提や注意 | `テストの前に DB コンテナを起動しておく。` |
| `{{ARCHITECTURE}}` | 主なディレクトリの役割、処理の流れ、層の境界（箇条書き） | `- src/server/: API。DB には repositories/ を通して触れる` |
| `{{CONVENTIONS}}` | コードから読み取りにくい規約や落とし穴（箇条書き） | `- 金額は税抜の整数（円）で持ち、表示するときに税を加える` |
| `{{DOCS_ROWS}}` | ほかの文書の表の行。既存の文書と、選んだモジュールの分 | `\| docs/api.md \| 外部 API の仕様 \|` |
| `{{WORKFLOW_RULES}}` | 実装の進め方。`workflow-modes.md` から選んだ文を写す | |
| `{{EXTRA_RULES}}` | プロジェクト固有の運用ルール（箇条書き） | `- 本番 DB には接続しない。` |

## decisions-log.md

| プレースホルダ | 内容 | 例 |
|---|---|---|
| `{{PROFILE}}` | 選んだプロファイル | `business-system` |
| `{{MODULES}}` | 選んだモジュール | `spec・task`、`なし（コアのみ）` |
| `{{SETUP_REASON}}` | この構成にした理由 | `業務ルールが多く、数か月の開発を見込むため` |
| `{{SKIPPED_MODULES}}` | 見送ったモジュールと理由 | `hooks（フォーマッタが未導入のため）` |
| `{{WORKFLOW_MODE}}` | 選んだ進め方 | `計画承認後は自走` |
| `{{APPROVAL_POINTS}}` | 承認が必要な操作。`workflow-modes.md` の表から写す | |
| `{{WORKFLOW_REASON}}` | その進め方を選んだ理由 | `設計は確認したいが、実装中の確認は減らしたいため` |

セットアップ中にほかの決定があれば、D-003 以降に追加する。

## update-docs

| プレースホルダ | 内容 | 例 |
|---|---|---|
| `{{UPDATE_DOCS_ROWS}}` | ほかの更新先の表の行。`{{DOCS_ROWS}}` に合わせる | `\| 外部 API の仕様 \| docs/api.md \|` |

`description` に `: ` や `#` を含む値を入れるときは、YAML として読めるよう全体を引用符で囲む。

## spec モジュール

`{{DOCS_ROWS}}` と `{{UPDATE_DOCS_ROWS}}` に加える行は `modules/spec.md` にある。

| プレースホルダ | 内容 | 例 |
|---|---|---|
| `{{SPEC_FOLDER_ROWS}}` | 使う分類の表の行。プロファイルの「spec の分類」から選ぶ | `\| business/ \| 業務の流れ、計算や締めのルール \|` |
| `{{SPEC_FOLDER_EXAMPLE}}` | 使う分類の 1 つ。末尾に `/` を付けない | `business` |

## rules モジュール

プロファイルに当てはまる雛形がない層だけで使う。

| プレースホルダ | 内容 | 例 |
|---|---|---|
| `{{RULE_PATHS}}` | 対象ファイルのパターン。複数あるときは `paths:` の行を増やす | `src/jobs/**/*.ts` |
| `{{RULE_TITLE}}` | 層の名前 | `非同期ジョブ` |
| `{{RULE_ITEMS}}` | 規約（箇条書き） | `- 同じジョブが 2 回実行されても、結果が変わらないようにする。` |

## agents モジュール

コマンドのプレースホルダは `CLAUDE.md` と同じ値を使う。分からないコマンドは行ごと消す。

| プレースホルダ | 内容 | 例 |
|---|---|---|
| `{{SPEC_LOCATION}}` | 仕様の場所。なければ、括弧ごと消す | `docs/spec/` |
| `{{REVIEW_POINTS}}` | プロジェクト固有の観点（箇条書き）。なければ行ごと消す | `- **金額**: 端数処理が既存の計算と一致しているか。` |

## hooks モジュール

| プレースホルダ | 内容 | 例 |
|---|---|---|
| `{{FORMAT_EXTENSIONS}}` | 整形する拡張子 | `".ts", ".tsx"` |
| `{{FORMAT_ARGV}}` | 整形コマンド。`modules/hooks.md` の表から選ぶ | `"ruff", "format"` |
| `{{FORMAT_RUNTIME}}` | スクリプトを動かすコマンド | `node`、`python`、`py` |
| `{{FORMAT_SCRIPT}}` | スクリプトの名前 | `format.mjs`、`format.py` |
