# プロファイル: web-service

不特定多数や顧客が使う Web サービス。公開 API、画面、DB を持ち、継続的にデプロイするものを想定する。

## 判定の手掛かり

- フロントエンドのフレームワーク（React / Next.js / Vue / Svelte など）と、API サーバーがある
- 会員登録、外部ログイン、課金、公開 API、SEO への対応がある
- クラウドやホスティングへのデプロイ設定、継続的デプロイの設定がある

**まぎらわしい種別**
- 利用者が社内や特定の取引先に限られ、業務の手順を支えるものは `business-system`。
- Web の技術で作っていても、端末にインストールして使うものは `standalone-app`。

**分からないときの質問**: 「使うのは一般の利用者や顧客ですか、それとも社内や取引先の担当者ですか？」

## 標準コマンド

探すときの候補。`package.json` の scripts、`Makefile`、CI の設定で確かめたものだけを `CLAUDE.md` に書く。

| 用途 | TypeScript 系 | Python |
|---|---|---|
| セットアップ | `npm ci`（ロックファイルに合わせて `pnpm install` / `yarn install`） | `uv sync` / `pip install -r requirements.txt` |
| 起動 | `npm run dev` | `uvicorn app.main:app --reload` / `python manage.py runserver` |
| ビルド | `npm run build` | — |
| テスト（全体） | `npm test` | `pytest` |
| テスト（1 件） | `npx vitest run <ファイル>` / `npx jest <ファイル>` | `pytest <ファイル>::<テスト名>` |
| lint・型 | `npm run lint` / `npx tsc --noEmit` | `ruff check .` / `mypy .` |
| フォーマット | `npx prettier --write <ファイル>` | `ruff format <ファイル>` |
| マイグレーション | `npx prisma migrate dev` など | `alembic upgrade head` / `python manage.py migrate` |

- マイグレーションとデプロイは `settings.json` の `allow` に入れず、`ask` にする。
- E2E テストは、起動しておくものと所要時間を `CLAUDE.md` に添える。

## rules の雛形

`paths:` は実際のフォルダに、本文は実際のコードの規約に合わせて直す。当てはまらない行と、存在しない層のファイルは作らない。

### `.claude/rules/frontend.md`

```markdown
---
paths:
  - "src/components/**/*.{ts,tsx}"
  - "src/app/**/*.tsx"
---

# フロントエンド

- 新しい部品を作る前に、`src/components/` に使えるものがないか探す。
- API の呼び出しは共通のクライアントを通し、部品の中で直接 `fetch` しない。
- 読み込み中・空・エラーの 3 つの状態を必ず表示する。
- 操作できる要素には適切な HTML 要素とラベルを使い、キーボードでも操作できるようにする。
- 秘密の値をクライアント側のコードや公開用の環境変数に置かない。
```

### `.claude/rules/api.md`

```markdown
---
paths:
  - "src/server/**/*.ts"
  - "src/app/api/**/*.ts"
---

# API

- 入力はサーバー側で必ず検証する。画面での検証に頼らない。
- 認証に加えて、対象のデータを操作してよい利用者かを毎回確かめる。
- エラーは共通の形式で返し、内部の詳細（SQL、スタックトレース）を含めない。
- 公開済みの応答から項目を削ったり、意味を変えたりしない。必要なら版を分ける。
- API を変えたら、API 仕様とテストも合わせて直す。
```

### `.claude/rules/database.md`

```markdown
---
paths:
  - "prisma/**/*"
  - "migrations/**/*"
---

# データベース

- スキーマの変更は必ずマイグレーションで行い、適用済みのファイルは書き換えない。
- 列の削除や改名は、追加 → 移行 → 削除に分け、古いコードが動いたまま適用できるようにする。
- 件数の多いテーブルでは、ロックの時間とインデックスへの影響を確かめる。
- 一覧の取得には上限を設け、N+1 が起きていないか確かめる。
- マイグレーションの実行前に、対象の DB が開発用であることを確かめる。
```

## spec の分類

`<docs>/spec/` の下に、必要なものだけ作る。

| フォルダ | 書く内容 |
|---|---|
| `feature/` | 機能ごとの目的、振る舞い、受け入れ条件 |
| `api/` | エンドポイント、入出力、エラー、認証。OpenAPI などの定義があれば、それを正とし場所だけを書く |
| `data/` | 主なデータの意味と関係、保持期間、個人情報の扱い |
| `quality/` | 性能、可用性、セキュリティ、対応ブラウザ、監視 |
