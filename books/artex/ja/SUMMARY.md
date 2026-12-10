# Summary

- [はじめに](README.md)

## 第 1 部 イントロダクション

- [イントロダクション](intro/README.md)
  - [ARTEX とはなにか](intro/what-is-artex.md)
  - [使ってよい範囲](intro/authorized-use.md)
  - [動作環境](intro/requirements.md)
  - [ARTEX の導入](intro/install.md)
- [基本的な使い方](basics/README.md)
  - [初回設定: 管理者のパスワードを決める](basics/setup.md)
  - [LLM: モデルへの接続を登録する](basics/llm.md)
  - [Tasks: 最初の調査を走らせる](basics/first-task.md)
  - [Findings: 所見とレポートを読む](basics/read-results.md)

## 第 2 部 仕組み

- [調査の進み方](how/README.md)
  - [エージェント: 役割ごとに分かれた LLM](how/agents.md)
  - [二つのグラフ: 探索の記録と資産の地図](how/graphs.md)

## 第 3 部 使い方

- [タスク](tasks/README.md)
  - [タスクを作る: 目標、スコープ、制約](tasks/create.md)
  - [タスクの画面: 進み具合を見る](tasks/detail.md)
  - [Chat: 走っているタスクに指示する](tasks/chat.md)
  - [一時停止、再開、削除、アーカイブ](tasks/control.md)
- [所見と証拠](results/README.md)
  - [Findings: 所見を整理する](results/findings.md)
  - [レポート: 所見ごとの報告書](results/reports.md)
  - [Traffic: 通信を記録して証拠にする](results/traffic.md)
  - [Tool runs と LLM records: 起きたことを後から調べる](results/audit.md)
- [資産](assets/README.md)
  - [Assets: 見つかった対象を一覧する](assets/assets.md)
  - [Asset blocking: 触れてはいけない対象を除く](assets/blocking.md)
- [LLM](llm/README.md)
  - [LLM プロファイル: モデルごとの接続](llm/profiles.md)
  - [プール、リトライ、レート制限](llm/pool.md)
- [危うい操作を止める仕組み](safety/README.md)
  - [Intercept rules: ツールの実行を止めて確かめる](safety/intercept-rules.md)
  - [Approvals: 承認を待つ要求に答える](safety/approvals.md)
- [拡張と通知](extend/README.md)
  - [Agents: プロンプトと道具を調整する](extend/agents.md)
  - [Skills、MCP、Tools: 道具を足す](extend/skills-mcp-tools.md)
  - [Notifications: 結果を外へ知らせる](extend/notify.md)
- [システム](system/README.md)
  - [System settings: 全体の既定値](system/settings.md)
  - [Logs: サーバーのログを読む](system/logs.md)
  - [Workspace: 作業ファイルを扱う](system/workspace.md)

## 第 4 部 運用

- [運用](ops/README.md)
  - [アクセスの制限: バインドアドレスと CORS](ops/network.md)
  - [データとバックアップ](ops/backup.md)
  - [更新: 自己更新とロールバック](ops/update.md)
  - [パスワードを忘れたとき](ops/password.md)

## 第 5 部 守る側の資料

- [ARTEX の痕跡を見つける](defense/README.md)
  - [ARTEX が標的に残すもの](defense/traces.md)
  - [Sigma と Suricata のルール](defense/rules.md)
  - [ホストの簡易調査スクリプト](defense/triage.md)

## 第 6 部 レシピ

- [`curl` と `jq` で API からタスクを作る](recipes/api-task.md)
- [`docker network create --internal` で閉じた検証環境を作る](recipes/isolated-lab.md)
- [OpenAI 互換のローカルモデルにつなぐ](recipes/local-llm.md)
- [モデルなしで画面と流れを確かめる](recipes/stub-llm.md)

## 付録

- [環境変数の一覧](appendix/env.md)
- [ポートとファイルの一覧](appendix/ports-files.md)
- [設定キーの一覧](appendix/settings.md)
- [API の一覧](appendix/api.md)
