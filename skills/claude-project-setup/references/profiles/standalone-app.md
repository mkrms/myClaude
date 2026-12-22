# プロファイル: standalone-app

利用者の端末で動くアプリ。デスクトップアプリ、CLI ツール、常駐ツールなどを想定する。

## 判定の手掛かり

- Electron、Tauri、WPF・WinForms・WinUI・MAUI などのデスクトップ用フレームワークがある
- `bin` の指定、コマンド引数の解析など、CLI のエントリポイントがある
- インストーラー、署名、自動更新、パッケージ配布の設定がある
- データを端末のファイルや SQLite に保存する

**まぎらわしい種別**
- 画面が Web の技術でも、配布して端末で動かすならこちらを選ぶ。
- サーバー側も同じリポジトリにあり、そちらの変更が多いなら `web-service` を主とし、配布の観点だけをここから補う。
- 他のプログラムから呼ばれるだけのライブラリは対象外。

**分からないときの質問**: 「どの OS で使いますか？」「利用者にはどうやって配布しますか？」

## 標準コマンド

探すときの候補。設定ファイルと CI で確かめたものだけを `CLAUDE.md` に書く。

| 用途 | Electron | Tauri | .NET | CLI（Node.js） | CLI（Python） |
|---|---|---|---|---|---|
| セットアップ | `npm ci` | `npm ci` | `dotnet restore` | `npm ci` | `uv sync` |
| 起動 | `npm run dev` / `npm start` | `npm run tauri dev` | `dotnet run --project <プロジェクト>` | `node <入口のファイル>` | `uv run <コマンド名>` |
| ビルド | `npm run build` | `npm run tauri build` | `dotnet build` | `npm run build` | `uv build` |
| テスト | `npm test` | `npm test` / `cargo test` | `dotnet test` | `npm test` | `pytest` |
| lint・型 | `npm run lint` / `npx tsc --noEmit` | `npm run lint` / `cargo clippy` | `dotnet format --verify-no-changes` | `npm run lint` | `ruff check .` |
| 配布物の作成 | `npx electron-builder` / `npx electron-forge make` | `npm run tauri build` | `dotnet publish -c Release` | `npm pack` | `uv build` |

- 配布物の公開（`npm publish`、ストアへの提出、リリースの作成）は `allow` に入れず、`ask` にする。
- `cargo` のコマンドを実行するフォルダ（Tauri では `src-tauri/`）を `CLAUDE.md` に書く。
- 特定の OS でしか作れない配布物があれば、作れる環境を `CLAUDE.md` に書く。

## rules の雛形

層が分かれていない小さなアプリでは rules を作らず、必要な行だけを `CLAUDE.md` の規約に書く。
作るときは、`paths:` を実際のフォルダに、本文を実際のコードの規約に合わせて直す。

### `.claude/rules/core.md`

```markdown
---
paths:
  - "src/core/**/*"
---

# 中核ロジック

- 画面・ファイル・OS の機能を直接呼ばず、引数や差し替えられる部品として受け取る。
- 保存するデータの形式を変えるときは、古い版のデータを読める移行処理とテストを用意する。
- 時間のかかる処理は中断でき、進み具合を伝えられるようにする。
- 画面なしで動くテストを用意する。
```

### `.claude/rules/platform.md`

```markdown
---
paths:
  - "src/platform/**/*"
  - "src/main/**/*"
---

# OS に依存する部分

- パスは標準の関数で組み立て、区切り文字や保存先を直接書かない。設定やデータは OS ごとの標準の場所に置く。
- 空白・日本語を含むパス、大文字と小文字の区別、書き込みできないフォルダを考慮する。
- 外部コマンドには引数を配列で渡し、文字列をつないでシェルに渡さない。
- 画面側に公開する機能は必要なものだけに絞り、受け取った値を検証する。
- ファイルの保存は、途中で止まっても元のデータが壊れないように行う。
- 動作を確かめていない OS があれば、報告で伝える。
```

### `.claude/rules/packaging.md`

```markdown
---
paths:
  - "build/**/*"
  - "electron-builder.*"
  - "src-tauri/tauri.conf.json"
---

# 配布

- 版の番号は決められた 1 か所だけで変え、変更履歴と合わせる。
- 署名の鍵や証明書のパスワードを、設定ファイルやログに書かない。
- アプリの識別子、保存先、更新の配信元を変えない。変えると、既存の利用者が更新やデータの引き継ぎをできなくなる。
- 開発時の起動だけでなく、作成した配布物でも動作を確かめる。
- 新規インストール、上書き更新、アンインストールの 3 つを確かめる。
```

## spec の分類

`<docs>/spec/` の下に、必要なものだけ作る。

| フォルダ | 書く内容 |
|---|---|
| `feature/` | 機能ごとの目的、振る舞い、受け入れ条件。CLI では引数、出力、終了コードも書く |
| `storage/` | 設定とデータの保存先、形式、版ごとの移行 |
| `distribution/` | 配布の方法、署名、更新、アンインストール時に残すもの |
| `platform/` | 対応する OS と版、OS ごとの差、必要な権限 |
