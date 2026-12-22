# {{PROJECT_NAME}}

{{PROJECT_SUMMARY}}

- 利用者と目的: {{USERS_AND_PURPOSE}}
- 技術: {{TECH_STACK}}

## コマンド

| 用途 | コマンド |
|---|---|
| セットアップ | `{{SETUP_COMMAND}}` |
| 起動 | `{{RUN_COMMAND}}` |
| ビルド | `{{BUILD_COMMAND}}` |
| テスト（全体） | `{{TEST_COMMAND}}` |
| テスト（1 件） | `{{TEST_SINGLE_COMMAND}}` |
| lint | `{{LINT_COMMAND}}` |
| フォーマット | `{{FORMAT_COMMAND}}` |

{{COMMAND_NOTES}}

## 構成の要点

{{ARCHITECTURE}}

## 規約

{{CONVENTIONS}}

## ドキュメント

| 場所 | 内容 |
|---|---|
| `{{DOCS_DIR}}/decisions-log.md` | 意思決定ログ（D-XXX）。設計や技術の判断を変える前に確認する |
{{DOCS_ROWS}}

コードや仕様を変えて記述が古くなったら、`update-docs` スキルで更新する。

## 運用ルール

{{WORKFLOW_RULES}}

共通:

- 不明点は 1 回にまとめて質問する。
- 頼まれていない機能追加や範囲の拡大はせず、必要なら提案する。
- 変更したら、関係するテストと lint を実行し、結果をそのまま報告する。実行できなかったものは「未確認」と伝える。
- `.env` などの認証情報は読まず、出力やコミットにも含めない。
{{EXTRA_RULES}}
