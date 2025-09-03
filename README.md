# Claude Code ワークフロー説明資料

## 概要

このワークフローは、Claude Codeを使用した開発作業を体系化し、効率的なタスク管理と実装を実現するためのフレームワークです。

## ディレクトリ構造

```
.claude/
├── commands/        # ワークフローコマンド定義
│   ├── onboard.md      # 作業復帰コマンド
│   ├── generate-task.md # タスク生成コマンド
│   └── launch-task.md   # タスク実行コマンド
├── docs/            # プロジェクトドキュメント
├── spec/            # 仕様書（アクティブ）
├── spec_bk/         # 仕様書バックアップ
├── tasks/           # タスク管理（アクティブ）
├── tasks_bk/        # タスクバックアップ
└── settings.local.json # Claude Code設定
```

## 各コマンドの役割

### 1. onboard コマンド
**目的**: 作業継続時の状況復帰

```mermaid
graph LR
    A[onboard実行] --> B[TASK.md確認]
    B --> C[関連ファイル読み込み]
    C --> D[作業準備完了報告]
    D --> E[次作業提案]
```

**実行タイミング**:
- 作業継続時
- `/clear`後の作業再開
- 長時間中断後の再開
- 複雑タスクの途中確認

### 2. generate-task コマンド
**目的**: 新規タスクの生成と管理

```mermaid
graph TD
    A[generate-task実行] --> B[要求分析]
    B --> C[最小機能単位でタスク分解]
    C --> D[優先順位付け]
    D --> E[タスクファイル生成]
    E --> F[仕様書との紐付け]
```

**生成されるタスクファイル構造**:
- **実装計画**: 全体的な実装方針
- **調査・追跡対象ファイル**: 関連ドキュメント一覧
- **Phase構成**: 段階的な実装手順
- **仕様**: 詳細要求事項
- **進捗メモ**: 作業状況記録

### 3. launch-task コマンド
**目的**: タスクの実行と完遂

```mermaid
graph TD
    A[launch-task実行] --> B{タスク複雑度判定}
    B -->|単純| C[直接実装開始]
    B -->|複雑| D[タスク再分解]
    
    D --> E[spec/配下に仕様生成]
    E --> F[generate-task再実行]
    F --> C
    
    C --> G[Phase 1: 調査・設計]
    G --> H[Phase 2: 実装]
    H --> I[Phase 3: 検証]
    I --> J[Phase Last: ドキュメント更新]
    J --> K[次タスク特定・提案]
```

## フェーズ別作業内容

### Phase 1: 調査・設計
- 現在の実装状況確認
- 既存コード調査
- 設計方針決定

### Phase 2: 実装
- 機能実装
- デバッグコード実装

### Phase 3: 検証
- テスト実行
- レビュー対応
- ビルド実行・エラー解消

### Phase Last: タスク・ドキュメント更新
- 実装知識の文書化
- ディレクトリ構造更新
- 新規タスクの特定
- 次タスクの提案

## 利用シーン別フロー

### 新規プロジェクト開始
```mermaid
sequenceDiagram
    participant Dev as 開発者
    participant Claude as Claude Code
    
    Dev->>Claude: 要求仕様提示
    Claude->>Claude: /generate-task 実行
    Claude->>Dev: タスク一覧生成・優先順位提示
    Dev->>Claude: /launch-task 実行
    Claude->>Dev: 実装完了・次タスク提案
```

### 作業継続時
```mermaid
sequenceDiagram
    participant Dev as 開発者
    participant Claude as Claude Code
    
    Dev->>Claude: /onboard 実行
    Claude->>Claude: TASK.md読み込み
    Claude->>Claude: 関連ファイル確認
    Claude->>Dev: 現状報告・次作業提案
    Dev->>Claude: /launch-task 実行
    Claude->>Dev: 実装継続・完了
```

## 設定ファイル (settings.local.json)

システム通知機能を提供:
- **Stop**: タスク停止時の音声通知
- **Notification**: 一般通知時の音声通知

## メリット

✅ **体系的な作業管理**: 段階的なフェーズ管理により作業の見通しが良い  
✅ **継続性の確保**: onboardコマンドにより中断・再開が容易  
✅ **品質保証**: 検証フェーズとドキュメント更新の組み込み  
✅ **スケーラビリティ**: 複雑タスクの自動分解機能  
✅ **トレーサビリティ**: 全工程の記録と追跡

## 推奨運用

1. **初回**: 要求仕様から`/generate-task`でタスク化
2. **実装**: `/launch-task`で段階的実装
3. **継続**: `/onboard`で作業復帰
4. **完了**: 自動的な次タスク提案で継続的開発

このワークフローにより、Claude Codeを使用した開発作業の効率性と品質を大幅に向上させることができます。