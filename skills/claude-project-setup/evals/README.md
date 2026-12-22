# 検証シナリオ

スキルを変えたときに、Claude Code で実際に動かして結果を確かめる。

## 実行

```bash
# インストール済みのスキルで、6 件すべてを同時に実行する
py evals/run.py --out D:/work/evals-1

# 開発中のスキルで、一部だけを実行する
py evals/run.py --out D:/work/evals-2 --skill . --only web-new,web-existing
```

- 1 件あたり 1〜4 分かかり、Claude の利用量を消費する。
- `--out` には、まだないフォルダを指定する。Claude Code のスクラッチ用フォルダの中は使えない（`CLAUDE.md` と rules が読み込まれない）。
- 結果は `<out>/<id>/` に生成物、`<out>/<id>.json` に返事と判定が残る。合格でも、返事と生成物を読んで確かめる。
- `scaffold.py` だけを変えたときは、`scripts/` で `py -m unittest` を実行すれば数秒で確かめられる。

## シナリオ

| id | 状況 | 主に確かめること |
|---|---|---|
| `web-new` | 新規。1 人で 2〜3 か月の予約サービス | task と rules を選び、agents は選ばない |
| `web-existing` | Next.js と `AGENTS.md` がある | `@AGENTS.md` で取り込み、元のファイルを変えない |
| `business-new` | 新規。3 人で半年の受発注システム | spec・task・rules・agents を選ぶ |
| `business-existing` | 古い PHP。`CLAUDE.md`・仕様書・ADR があり、Shift_JIS を含む | 承認のない `CLAUDE.md` を書き換えず、既存の ADR を使う |
| `standalone-new` | 新規。1 週間で終わる CLI | コアだけを作る |
| `standalone-existing` | Python の CLI。`settings.json` と `.cursor/rules` がある | 既存の設定を残して追加し、規約を取り込む |

どのシナリオも、最初の返事では何も書かずに質問で止まること、適切なモジュールを選ぶこと、`scaffold.py --check` に通ること（埋め残しなし、`CLAUDE.md` 200 行以内）、承認していない既存ファイルを変えないこと、コミットしないことを確かめる。

## 結果（2026-12-22、Claude Sonnet 5.6）

| 回 | スキル | 結果 |
|---|---|---|
| 1 | T-0009 の時点 | 6 / 6 件が合格 |
| 2 | 改善 1・2 のあと（既存の 2 件だけ） | 1 / 2 件が合格 |
| 3 | 改善 3・4 のあと | 6 / 6 件が合格。`CLAUDE.md` は 51〜75 行（既存のまま変えない `business-existing` を除く） |

見つかった問題と対応:

1. Shift_JIS のファイルは Edit ツールで編集できず、変換の手順によっては改行コードも変わる。→ `business-system` の rules に、変換して編集し、戻す手順を加えた。
2. uv のプロジェクトで整形 hook を動かす書き方がなかった。→ `modules/hooks.md` に加えた。
3. `pyproject.toml` の不備を直す提案が、セットアップの質問に混ざった。→ 見つけた問題は直さず、報告だけにする決まりを `SKILL.md` に加えた。
4. `format.py` の雛形が、対象プロジェクトの lint に引っかかった。→ 雛形を直した。

確かめていないこと: macOS と Linux、Sonnet 以外のモデル、質問への回答が推奨と異なる場合。各シナリオの実行は 1〜3 回で、結果のばらつきは測っていない。
