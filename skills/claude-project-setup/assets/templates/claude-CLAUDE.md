# {{PROJECT_NAME}} 開発ガイド（詳細）

ルート `CLAUDE.md` の詳細版。開発に必要な知見・ドキュメント所在・禁止事項をここに集約する。

---

## 1. プロジェクト概要

- **目的**: {{PROJECT_PURPOSE}}
- **対象ユーザー / 最終ゴール**: {{TARGET_AND_GOAL}}
- **技術スタック**: {{TECH_STACK}}
- **公開・配布**: {{PUBLISHING}}

## 2. 開発方針（フェーズ）

| フェーズ | 目的 | 概要 |
|---|---|---|
| 1 | {{PHASE1_GOAL}} | {{PHASE1_SCOPE}} |
| 2 | {{PHASE2_GOAL}} | {{PHASE2_SCOPE}} |
| 3 | {{PHASE3_GOAL}} | {{PHASE3_SCOPE}} |

詳細なスコープは `.claude/docs/{{PROJECT_SLUG}}-inventory.md`（棚卸）を参照。

## 3. 技術スタックの決定事項

{{TECH_DECISIONS}}

- 設計判断の経緯は `.claude/docs/decisions-log.md` に記録する。

## 4. ドキュメント構成（所在）

```
CLAUDE.md                      … プロジェクト概要のみ（このファイルへの誘導）
.claude/
├─ CLAUDE.md                  … 本ファイル（開発ガイド詳細）
├─ docs/                      … 設計ドキュメント・棚卸・意思決定ログ
├─ spec/
│  ├─ feature/               … 機能仕様
│  ├─ infra/                 … 機能外: 公開・通信・ビルド
│  ├─ design/                … 機能外: デザイン方針
│  └─ quality/               … 機能外: テスト・レビュー方針
├─ agents/                    … エージェント定義（designer / implementer / code-reviewer / tester）
└─ skills/                    … プロジェクトローカルのスキル（update-docs / feature-spec など）
```

- **ドキュメント全般** → `.claude/docs/`
- **機能仕様** → `.claude/spec/feature/`
- **機能外仕様** → `.claude/spec/` 配下にディレクトリを分けて保存（infra / design / quality など）

## 5. エージェント構成

| 名前 | 役割 |
|---|---|
| `designer` | 仕様・設計の起こし（docs / spec の執筆、現状調査） |
| `implementer` | 実装（{{IMPLEMENTER_CONTEXT}}） |
| `code-reviewer` | コードレビュー（既存の `/code-review` skill も活用） |
| `tester` | テスト（{{TESTER_CONTEXT}}） |

## 6. 禁止事項・厳守事項

### ❌ 禁止
- **承認なしに次のステップへ進むこと。** 各エージェントの完了時・作業の区切りごとに、必ずユーザーへ
  「次へ進んでよいか」の承認を求める。
- **承認なしの `git commit` / `git push`。** ブランチ作成・差分提示・コミット文案の提示までは可。
  実際のコミット／プッシュはユーザーの承認後のみ。
- プロジェクトの資産（ソース・データ・設定）への破壊的変更を、確認なしに行うこと。
- `git init`（リポジトリはユーザーが用意する。こちらから初期化しない）。
{{EXTRA_PROHIBITIONS}}

### ✅ 厳守・推奨
- **不明点は、できるだけ一度にまとめて質問する。**（細切れに聞かない）
- 効率化のため、必要に応じて **git workflow / エージェントの並列起動**を活用してよい。
- 仕様にない追加・スコープ拡大を独断でしない（必要なら提案して承認を得る）。
{{EXTRA_MUSTS}}

## 7. よく使うワークフロー

- **設計** → `designer` で docs / spec を起こす → 承認 → 実装へ。
- **実装** → `implementer` が実装 → {{IMPL_VERIFY}} → `code-reviewer` → `tester` → 承認 →
  コミット文案提示 → 承認後コミット。
