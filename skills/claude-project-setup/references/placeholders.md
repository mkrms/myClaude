# プレースホルダ一覧

`assets/templates/` の各雛形が持つ `{{...}}` の意味と、何で埋めるか。自動調査とヒアリングの結果を
ここに対応づけて置換する。値が未定なら「未定」または空欄（枠だけ残す）でよい。

## プロジェクト共通
| プレースホルダ | 意味 | 例 |
|---|---|---|
| `{{PROJECT_NAME}}` | プロジェクト名（表示名） | `MOMOTETSU` |
| `{{PROJECT_SLUG}}` | ファイル名用スラッグ（kebab-case） | `momotetsu` |
| `{{PROJECT_SUMMARY}}` | 概要（数行）。root CLAUDE.md 冒頭になる | 「2〜8人で遊べる…」 |
| `{{PROJECT_SUMMARY_SHORT}}` | 一言要約（エージェント冒頭用） | 「2〜8人の桃鉄ライク双六」 |
| `{{PROJECT_PURPOSE}}` | 目的 | |
| `{{TARGET_AND_GOAL}}` | 対象ユーザー / 最終ゴール | |
| `{{TECH_STACK}}` | 技術スタック | `Unity 6000.x（URP/2D）` |
| `{{PUBLISHING}}` | 公開・配布先 | `WebGL / itch.io` |
| `{{TODAY}}` | セットアップ実施日（絶対日付 YYYY-MM-DD） | `2026-06-30` |

## フェーズ
| プレースホルダ | 意味 |
|---|---|
| `{{PHASE1_GOAL}}` / `{{PHASE1_SCOPE}}` | P1 の目的 / 概要 |
| `{{PHASE2_GOAL}}` / `{{PHASE2_SCOPE}}` | P2 の目的 / 概要 |
| `{{PHASE3_GOAL}}` / `{{PHASE3_SCOPE}}` | P3 の目的 / 概要 |

フェーズが 3 つ無い・段階分けが不要なプロジェクトなら、行を減らすかフェーズ表自体を簡素化してよい。

## 技術・決定
| プレースホルダ | 意味 |
|---|---|
| `{{TECH_DECISIONS}}` | `.claude/CLAUDE.md` の技術決定事項（箇条書き） |
| `{{INITIAL_DECISIONS}}` | decisions-log に追記する D-003 以降の初期決定（あれば） |

## エージェント依存（実装対象で変わる）
| プレースホルダ | 意味 | Unity 例 | Web/サーバ例 |
|---|---|---|---|
| `{{IMPLEMENTER_CONTEXT}}` | implementer の description 末尾 | `UnityMCP 経由で C# スクリプト・シーン・SO を作成` | `TypeScript/React の実装、API/DB 配線` |
| `{{IMPLEMENTER_INTRO}}` | implementer 本文の導入 | `UnityMCP を通じて Unity エディタを操作します。` | `実装はリポジトリのソースを直接編集します。` |
| `{{IMPLEMENTER_HOWTO}}` | 実装手段の具体 | `UnityMCP でスクリプト/シーン/コンポーネント設定` | `ソース編集・依存追加・マイグレーション` |
| `{{IMPL_VERIFY}}` | 実装直後の検証手段 | `read_console でコンパイルエラー確認` | `型チェック・lint・dev server 起動確認` |
| `{{IMPLEMENTER_EXTRA}}` | 追加指針（任意） | `パスは Assets/ 基準。新規シーンに Camera/Light` | |
| `{{TESTER_CONTEXT}}` | tester の description 内 | `Unity Test Framework（NUnit）の EditMode/PlayMode テスト` | `Vitest/Jest のユニット・統合テスト` |
| `{{TESTER_INTRO}}` | tester 本文の導入 | `Unity Test Framework（NUnit）でテストを書き、実行します。` | |
| `{{TESTER_RUN}}` | テスト実行手段 | `UnityMCP の run_tests` | `npm test / pytest` |
| `{{TEST_FRAMEWORK}}` | quality 方針のフレームワーク名 | `Unity Test Framework（NUnit）` | `Vitest` |
| `{{DESIGNER_EXTRA}}` | designer の追加指針（任意） | `固有名称・素材を流用しない` | |

## 規約（汎用デフォルトを入れる。プロジェクト都合で調整可）
| プレースホルダ | 意味 |
|---|---|
| `{{EXTRA_PROHIBITIONS}}` | 追加の禁止事項（任意。例: Unity シーン/アセットの破壊的変更） |
| `{{EXTRA_MUSTS}}` | 追加の厳守・推奨（任意。例: パス規約・実装後の確認手順） |

## 棚卸・仕様一覧
| プレースホルダ | 意味 |
|---|---|
| `{{INVENTORY_ROWS}}` | inventory の要素一覧テーブル行（`\| 要素 \| フェーズ \| 概要 \| 仕様ファイル \|`）。初期は数行でよい |
| `{{NEXT_ACTIONS}}` | 次のアクション（最初に仕様化する機能など） |
| `{{FEATURE_ROWS}}` | spec/feature/README の一覧行。最初は空でルールだけ残してよい |
