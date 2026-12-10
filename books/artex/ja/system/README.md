# システム

LLM を切り替えたいとき、通信の記録をオンにしたいとき、通知を止めたいとき、ARTEX の画面で探す場所は、サイドバーの「System」の見出しの下である。ここには、十一の項目が並ぶ。

| 項目 | 何を決めるか | 本書の説明 |
|---|---|---|
| LLM | モデルへの接続とローテーション | [「LLM」](../llm/README.md) |
| Agents | エージェントのプロンプトと道具、トリガー | [「Agents: プロンプトと道具を調整する」](../extend/agents.md) |
| MCP、Skills、Tools | 道具の追加 | [「Skills、MCP、Tools: 道具を足す」](../extend/skills-mcp-tools.md) |
| Notifications | 所見の通知 | [「Notifications: 結果を外へ知らせる」](../extend/notify.md) |
| Intercept rules、Approvals | ツールの実行の傍受と承認 | [「危うい操作を止める仕組み」](../safety/README.md) |
| Asset blocking | 資産の登録を止めるチェック | [「Asset blocking: 触れてはいけない対象を除く」](../assets/blocking.md) |
| Logs | サーバーのログ | [「Logs: サーバーのログを読む」](logs.md) |
| System settings | 全体のスイッチ | [「System settings: 全体の既定値」](settings.md) |

サイドバーの上の「Features」の見出しの下にある「Workspace」も、この章で扱う。タスクの画面ではなく、ARTEX が作業ファイルを置くディレクトリを、そのまま開く画面である（[「Workspace: 作業ファイルを扱う」](workspace.md)）。

1. [「System settings: 全体の既定値」](settings.md): 通信の記録、グローバルプロキシ、Web 検索、ワーカーの数、表示の言語。
2. [「Logs: サーバーのログを読む」](logs.md): 画面のログと、`docker logs` と、データベースの三つの関係。
3. [「Workspace: 作業ファイルを扱う」](workspace.md): データのディレクトリを、画面から見る。
