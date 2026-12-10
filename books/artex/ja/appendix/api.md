# API の一覧

画面のボタンはどれも ARTEX の API を呼ぶ。同じ経路は `curl` からも呼べて、本書の実行例の多くは、そうして採った。ソースに登録された経路は 260 本あった（`server/` の `mux.HandleFunc` を数え、横からの質問の九本を展開した）。このページはそれを働きごとに並べた。

本書の各章で呼んだ経路は、入力も出力も確かめてある。それ以外の説明はソースのハンドラーの名前とコメントから読み取っただけである。使う前に、検証環境で試す。

## つなぎ方

経路はすべて `/api/` の下にある。ベースの URL は画面と同じ `http://127.0.0.1:8787` である。トークンなしで呼べるのは、`GET /api/auth/status`、`POST /api/auth/init`、`POST /api/auth/login`、`GET /api/health` の四つだけである。`POST /api/auth/change-password` は共通の認証を通らないが、ハンドラー自身がトークンを調べ、なければ 401 を返す。画面の静的ファイル（`/` など）も認証なしで返る。守られるのは、API の呼び出しである。

トークンは `POST /api/auth/login` で受け取る（[「`curl` と `jq` で API からタスクを作る」](../recipes/api-task.md)）。渡さないか、無効なトークンを渡すと、どちらも 401 になる。

```console
$ curl -s http://127.0.0.1:8787/api/tasks
{"error":"Authentication is required"}
$ curl -s -H 'Authorization: Bearer abc' http://127.0.0.1:8787/api/tasks
{"error":"The token is invalid or has expired"}
```

トークンの渡し方は三通りある。どれも、`200` が返った。

```console
$ curl -s -o /dev/null -w '%{http_code}\n' \
    -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/stats
200
$ curl -s -o /dev/null -w '%{http_code}\n' \
    -H "Cookie: artex_token=$TOKEN" http://127.0.0.1:8787/api/stats
200
$ curl -s -o /dev/null -w '%{http_code}\n' \
    "http://127.0.0.1:8787/api/stats?token=$TOKEN"
200
```

`?token=` は、SSE の接続のための経路である（ソースのコメントには `for SSE connections` とだけある）。ブラウザの `EventSource` はヘッダーを付けられないので、その代わりに使われる。URL に載るので、前にリバースプロキシを置くと、そのアクセスログにトークンが残りうる。`curl` では、ヘッダーで渡す。

誤りの本文は `{"error":"…"}` の形である。本文が JSON として読めなければ、400 になる。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" \
    -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/tasks -d '{'
{"error":"bad json: unexpected EOF"}
```

存在しない `/api/` の経路は JSON ではなく、テキストの 404 が返る。ソースにある誤りの文言の原文は韓国語、英語、中国語に分かれている。翻訳の表にあるものはサーバーの `output_language`（検証環境では `en`）の翻訳に置き換えて返る。翻訳の表にないものはソースの原文のまま出る（多くは英語で、韓国語や中国語のものもある）。番号は、文字列で渡し、文字列で返るものがある（タスクの `id`、`agent_id` など）。SSE で流れるのは、`/api/logs/stream`、`/api/update/stream`、`/api/exploration/activity/stream`、`/api/side-questions/{requestID}/events` の四つで、`curl -N` で読める。

## 認証と状態

パスワードとトークンの経路である。パスワードの決め方は[「初回設定: 管理者のパスワードを決める」](../basics/setup.md)、変え方と忘れたときは[「パスワードを忘れたとき」](../ops/password.md)にある。

| 経路 | 働き |
|---|---|
| `GET /api/auth/status` | パスワードが決まっているかを返す。認証は要らない |
| `POST /api/auth/init` | 最初の管理者のパスワードを決める。設定トークンが要る。認証は要らない |
| `POST /api/auth/login` | ユーザー名とパスワードを渡して、トークンを受け取る。認証は要らない |
| `POST /api/auth/change-password` | パスワードを変える。トークンと `old_password` が要る。変えると、それまでのトークンはすべて使えなくなり、新しいトークンが返る |
| `GET /api/health` | 生きているかと、バージョンを返す。認証は要らない |
| `GET /api/stats` | エンジンの状態、LLM の設定の有無、通信と資産の件数 |
| `GET /api/logs` | メモリ上のバッファにある、直近のログ |
| `GET /api/logs/history` | データベースにある、古いログ |
| `GET /api/logs/stream` | ログを SSE で流し続ける |
| `GET /api/update/check` | 新しいバージョンがあるかを、GitHub に尋ねる |
| `POST /api/update/apply` | 更新を適用する |
| `POST /api/update/rollback` | 一つ前のバージョンに戻す |
| `GET /api/update/stream` | 更新の進み具合を SSE で流す |

## タスクの一覧と操作

作り方は[「タスクを作る: 目標、スコープ、制約」](../tasks/create.md)と[「`curl` と `jq` で API からタスクを作る」](../recipes/api-task.md)、止め方と片づけ方は[「一時停止、再開、削除、アーカイブ」](../tasks/control.md)にある。

| 経路 | 働き |
|---|---|
| `GET /api/tasks` | タスクの一覧。`{"active", "tasks"}` で返る |
| `POST /api/tasks` | タスクを作る |
| `GET /api/tasks/{id}` | タスク一つの詳細。目標と所見の件数（`goals_total`、`goals_met`、`findings`）は、どの状態のタスクでも 0 である（一覧は正しい） |
| `PATCH /api/tasks/{id}` | 名前などの属性を直す |
| `DELETE /api/tasks/{id}` | タスクを消す |
| `POST /api/tasks/{id}/control` | 一時停止と再開 |
| `POST /api/tasks/control/batch` | 複数のタスクを、まとめて一時停止か再開する。`action` は `pause` か `resume` |
| `POST /api/active` | 画面で開くタスクを決める。本文は `{"id": "…"}`。一時停止中のタスクも完了したタスクも、状態は変わらなかった |
| `PATCH /api/tasks/{id}/category` | タスクの分類を変える |
| `POST /api/tasks/category/batch` | 選んだタスクを、まとめて一つの分類に移す |
| `GET /api/task-categories` | 分類の一覧 |
| `POST /api/task-categories` | 分類を作る |
| `PATCH /api/task-categories/{id}` | 分類の名前を変える |
| `DELETE /api/task-categories/{id}` | 分類を消す |
| `GET /api/task-templates` | テンプレートの一覧 |
| `POST /api/task-templates` | テンプレートを作る |
| `PATCH /api/task-templates/{id}` | テンプレートを直す |
| `DELETE /api/task-templates/{id}` | テンプレートを消す |
| `POST /api/tasks/{id}/archive` | タスクのアーカイブを受け付ける。`202` で返り、実際の処理はあとから進む |
| `POST /api/tasks/archive/batch` | 複数のタスクを、まとめてアーカイブする |
| `GET /api/task-archives` | アーカイブの一覧 |
| `GET /api/task-archives/{id}` | アーカイブ一つの詳細 |
| `POST /api/task-archives/{id}/restore` | アーカイブからタスクを戻す |
| `POST /api/task-archives/restore/batch` | 複数のアーカイブを、まとめて戻す |
| `DELETE /api/task-archives/{id}` | アーカイブを消す |
| `POST /api/task-archives/delete/batch` | 複数のアーカイブを、まとめて消す |

## タスクの目標、制約、範囲、LLM

目標と制約の効き方は[「タスクの画面: 進み具合を見る」](../tasks/detail.md)、タスクごとの資産のルールは[「Asset blocking: 触れてはいけない対象を除く」](../assets/blocking.md)にある。

| 経路 | 働き |
|---|---|
| `GET /api/tasks/{id}/goals` | 目標の一覧 |
| `POST /api/tasks/{id}/goals` | 目標を足す。終わったタスクや止まったタスクは、動き出す |
| `PATCH /api/tasks/{id}/goals/{gid}` | 目標を直す。同じく、タスクが動き出す |
| `DELETE /api/tasks/{id}/goals/{gid}` | 目標を消す。タスクは動き出さない |
| `GET /api/tasks/{id}/constraints` | Behavior Constraints の一覧 |
| `POST /api/tasks/{id}/constraints` | 制約を足す。プランナーには知らせない |
| `PATCH /api/tasks/{id}/constraints/{cid}` | 制約を直す |
| `DELETE /api/tasks/{id}/constraints/{cid}` | 制約を消す |
| `GET /api/tasks/{id}/scope` | 許可の範囲の一覧 |
| `POST /api/tasks/{id}/scope` | 範囲を足す |
| `DELETE /api/tasks/{id}/scope/{sid}` | 範囲を消す |
| `GET /api/tasks/{id}/intercept-rules` | このタスクだけの、資産のブロックと許可のルールの一覧 |
| `POST /api/tasks/{id}/intercept-rules` | 資産のルールを足す |
| `PUT /api/tasks/{id}/intercept-rules/{rid}` | 資産のルールを直す |
| `DELETE /api/tasks/{id}/intercept-rules/{rid}` | 資産のルールを消す |
| `POST /api/tasks/{id}/intercept-rules/{rid}/toggle` | 資産のルールのオンとオフを切り替える |
| `PUT /api/tasks/{id}/llm` | タスクに、LLM プロファイルを割り当てる |
| `GET /api/tasks/{id}/llm/resolution` | タスクの各役割が、どのプロファイルに決まるか |

## Intent とワーカー

Intent は次に調べる方向である（[「二つのグラフ: 探索の記録と資産の地図」](../how/graphs.md)）。ワーカーへの指示は[「Chat: 走っているタスクに指示する」](../tasks/chat.md)にある。

| 経路 | 働き |
|---|---|
| `POST /api/tasks/{id}/intents/{iid}/control` | Intent を一時停止、再開、取り消す。`action` は `pause`、`resume`、`cancel`。取り消しには `reason` が要り、`mode` は `soft`（既定）か `hard` |
| `POST /api/tasks/{id}/intents/{iid}/messages` | その Intent を担当するワーカーに、メッセージを送る。Intent が一時停止中で、タスクが動いているときだけ受け付ける（そうでなければ 409）。本文は 4000 文字まで、`request_id` は 1〜128 文字（英数字と `-`、`_`、`.`、`:`） |
| `POST /api/tasks/{id}/intents/{iid}/rerun` | `blocked`、`exhausted`、`stopped` の Intent を、もう一度走らせる |
| `POST /api/tasks/{id}/intents/rerun-blocked` | `blocked` の Intent を、まとめてもう一度走らせる |
| `GET /api/exploration/frontier` | 着手を待っている Intent。`task` と `limit` を取る |
| `GET /api/exploration/intents` | Intent の一覧 |
| `GET /api/exploration/graph` | 探索のグラフ |
| `GET /api/exploration/nodes` | グラフのノードをページ分けで返す。つながる線と、隣のノードも付く |
| `GET /api/exploration/activity` | タスクの動きの記録。直近の分 |
| `GET /api/exploration/activity/history` | 動きの記録の、過去の分 |
| `GET /api/exploration/activity/stream` | 動きの流れを SSE で流す |
| `GET /api/exploration/activity/{seq}` | 一つの動きの、詳しい中身 |
| `GET /api/exploration/main-sessions` | メインのエージェントの会話の区切りの一覧 |
| `POST /api/exploration/main-session/new` | メインのエージェントの会話を、新しい区切りで始める。グラフ、資産、目標は、そのまま残る |
| `GET /api/exploration/tokens` | メインのエージェント、プランナー、各ワーカーのトークンの使用量 |

## 所見と報告書

所見の読み方は[「Findings: 所見を整理する」](../results/findings.md)、報告書は[「レポート: 所見ごとの報告書」](../results/reports.md)にある。所見にはノードの番号（`id`）と、保存された番号（`finding_id`）がある。所見を一件ずつ扱う経路（`/api/exploration/findings/{id}` の下のすべて）と書き出しには、`finding_id` を渡す。

| 経路 | 働き |
|---|---|
| `GET /api/exploration/findings` | 所見の一覧。`task` を付けると、そのタスクの分が配列で返る。付けないと全体の所見で、`page` か `limit` を付けたときだけ `{items, total, page, page_size}` で返る |
| `GET /api/exploration/findings/groups` | タスクごとにまとめた所見 |
| `GET /api/exploration/findings/asset-tree` | 資産ごとの木。所見のある資産と、その祖先 |
| `GET /api/exploration/findings/stats` | 所見の集計 |
| `GET /api/exploration/findings/export` | 所見の書き出し。`format` が要る。`scope=selected` のときだけ、`ids` に `finding_id` を渡す |
| `GET /api/exploration/findings/{id}` | 所見一つの詳細 |
| `GET /api/exploration/findings/{id}/lineage` | 所見にたどり着いた道すじ。根から所見までの部分グラフ |
| `POST /api/exploration/findings/{id}/deepen` | 所見を掘り下げる、優先度の高い Intent を作る。終わったタスクは、動き出すか順番待ちになる |
| `GET /api/exploration/findings/{id}/retests` | 所見の再テストの一覧 |
| `POST /api/exploration/findings/{id}/retests` | 再テストを始める |
| `GET /api/exploration/findings/retests/active` | 動いている再テスト |
| `PATCH /api/exploration/findings/{id}` | 所見の状態などを直す |
| `DELETE /api/exploration/findings/{id}` | 所見を消す |
| `GET /api/exploration/findings/{id}/traffic` | 所見に結びついた通信の一覧 |
| `POST /api/exploration/findings/{id}/traffic` | 通信を所見に結びつける |
| `PATCH /api/exploration/findings/{id}/traffic/{binding_id}` | 結びつきを直す |
| `DELETE /api/exploration/findings/{id}/traffic/{binding_id}` | 結びつきを外す |
| `PUT /api/exploration/findings/{id}/traffic/order` | 結びついた通信の並びを決める |
| `GET /api/exploration/findings/{id}/traffic/{binding_id}` | 結びついた通信の、要求と応答の詳細 |
| `GET /api/exploration/findings/{id}/traffic/{binding_id}/body` | 結びついた通信の本文 |
| `GET /api/report` | タスクの報告書。Markdown で返る。`task` を取る |

## 資産と会社

一覧と登録は[「Assets: 見つかった対象を一覧する」](../assets/assets.md)、ブロックは[「Asset blocking: 触れてはいけない対象を除く」](../assets/blocking.md)にある。`POST /api/assets` は、ブロックのルールの外にある。

| 経路 | 働き |
|---|---|
| `GET /api/assets` | 資産の一覧 |
| `GET /api/assets/counts` | 種類ごとの資産の件数 |
| `POST /api/assets` | 資産を登録する |
| `DELETE /api/assets` | 資産を消す |
| `GET /api/companies` | 会社の一覧 |
| `POST /api/companies` | 会社を作る |
| `GET /api/companies/{id}` | 会社一つの詳細 |
| `DELETE /api/companies/{id}` | 会社を消す |
| `POST /api/companies/{id}/scope` | 会社の範囲を足す |
| `POST /api/companies/reattribute` | 資産を、会社に付け直す |
| `GET /api/tasks/{id}/coverage` | 資産のテストの進み具合。母数、テスト済み、残り |
| `GET /api/tasks/{id}/coverage-graph` | 資産のカバレッジのグラフ |
| `GET /api/tasks/{id}/asset-refs` | ある資産に結びつく、Intent、Fact、所見 |
| `GET /api/tasks/{id}/intent-assets` | Intent に結びついた資産 |
| `POST /api/tasks/{id}/assets` | 資産をタスクに結びつける |
| `DELETE /api/tasks/{id}/assets/{assetID}` | 資産の結びつきを外す |
| `GET /api/asset-intercept/rules` | Asset blocking のルールの一覧 |
| `POST /api/asset-intercept/rules` | ルールを足す |
| `PUT /api/asset-intercept/rules/{id}` | ルールを直す |
| `DELETE /api/asset-intercept/rules/{id}` | ルールを消す |
| `POST /api/asset-intercept/rules/{id}/toggle` | ルールのオンとオフを切り替える |
| `GET /api/sync/scopesentry/status` | ScopeSentry との同期の状態 |
| `POST /api/sync/scopesentry/datasource` | 同期先の URL と API キーを保存する |
| `GET /api/sync/scopesentry/projects` | 同期先のプロジェクトの一覧 |
| `GET /api/sync/scopesentry/tasks` | 同期先のタスクの一覧 |
| `POST /api/sync/scopesentry/sync` | 資産を取り込む |

## 通信の記録

記録の読み方は[「Traffic: 通信を記録して証拠にする」](../results/traffic.md)にある。

| 経路 | 働き |
|---|---|
| `GET /api/traffic` | 記録した通信の一覧 |
| `GET /api/traffic/hosts` | ホストごとの集計 |
| `DELETE /api/traffic` | `host` に渡した文字列を含むホストの通信を、すべて消す。`host` は必須 |
| `DELETE /api/traffic/hosts` | 選んだホストの通信を消す |
| `DELETE /api/traffic/all` | すべての通信を消す |
| `GET /api/traffic/exchange` | 一つの通信の、要求と応答 |
| `GET /api/traffic/blob` | 本文をそのまま取る。`hash` を渡す。ダウンロードとして返る |

## Chat と会話

タスクの Chat は[「Chat: 走っているタスクに指示する」](../tasks/chat.md)にある。横から聞く `/btw` の経路はメインのエージェント、ワーカー、会話の三か所に、同じ形である。

| 経路 | 働き |
|---|---|
| `POST /api/chat` | タスクのメインのエージェントに、メッセージを送る。`task` を取る。本文は `message`、`attachments`、`seg` |
| `POST /api/chat/upload` | Chat に添付するファイルを上げる |
| `GET /api/chat/mentions` | `@` で呼べる対象の検索。`kind` と `q` を取る |
| `GET /api/tasks/{id}/chat/status` | メインのエージェントが答えている最中か |
| `POST /api/tasks/{id}/chat/stop` | 答えている一回を止める |
| `GET /api/conversations` | 会話の一覧（サイドバーの Chat） |
| `POST /api/conversations` | 会話を作る |
| `POST /api/conversations/delete/batch` | 会話を、まとめて消す |
| `PATCH /api/conversations/{id}` | 会話の名前を変える |
| `PATCH /api/conversations/{id}/profile` | 会話が使う LLM プロファイルを変える |
| `DELETE /api/conversations/{id}` | 会話を消す |
| `GET /api/conversations/{id}/messages` | 会話のメッセージの一覧 |
| `POST /api/conversations/{id}/messages` | 会話にメッセージを送る |
| `POST /api/conversations/{id}/stop` | 会話の答えを止める |
| `GET /api/conversations/{id}/messages/{seq}` | メッセージ一つの詳細 |
| `GET /api/tasks/{id}/chat/side-questions` | メインのエージェントへの、横からの質問の履歴 |
| `POST /api/tasks/{id}/chat/side-questions` | 横から質問する |
| `DELETE /api/tasks/{id}/chat/side-questions` | 横からの質問の履歴を消し、答えている最中のものを止める |
| `GET /api/tasks/{id}/intents/{iid}/side-questions` | ワーカーへの、横からの質問の履歴 |
| `POST /api/tasks/{id}/intents/{iid}/side-questions` | ワーカーに、横から質問する |
| `DELETE /api/tasks/{id}/intents/{iid}/side-questions` | ワーカーへの、横からの質問の履歴を消す。答えている途中のものも止める |
| `GET /api/conversations/{id}/side-questions` | 会話への、横からの質問の履歴 |
| `POST /api/conversations/{id}/side-questions` | 会話に、横から質問する |
| `DELETE /api/conversations/{id}/side-questions` | 会話への、横からの質問の履歴を消す。答えている途中のものも止める |
| `GET /api/side-questions/{requestID}/events` | 横からの質問の答えを SSE で流す |
| `POST /api/side-questions/{requestID}/cancel` | 横からの質問を取り消す |

## LLM とトークン

接続の登録は[「LLM: モデルへの接続を登録する」](../basics/llm.md)と[「LLM プロファイル: モデルごとの接続」](../llm/profiles.md)、プールとリトライは[「プール、リトライ、レート制限」](../llm/pool.md)、記録は[「Tool runs と LLM records: 起きたことを後から調べる」](../results/audit.md)にある。

| 経路 | 働き |
|---|---|
| `GET /api/llm` | 有効な LLM の設定 |
| `POST /api/llm` | LLM の設定を保存する |
| `POST /api/llm/test` | 接続を試す。30 秒で打ち切られる |
| `POST /api/llm/models` | モデルの一覧を、相手の `/models` から取る |
| `GET /api/llm/profiles` | プロファイルの一覧 |
| `POST /api/llm/profiles` | プロファイルを保存する |
| `DELETE /api/llm/profiles/{id}` | プロファイルを消す |
| `POST /api/llm/profiles/active` | 有効にするプロファイルを決める |
| `GET /api/llm/retry-policy` | リトライの方針 |
| `POST /api/llm/retry-policy` | リトライの方針を保存する |
| `GET /api/llm/pool` | プールの状態 |
| `POST /api/llm/pool/reset` | プールの状態を戻す |
| `GET /api/llm/records` | LLM records の一覧 |
| `DELETE /api/llm/records` | `task` に渡したタスクの LLM records を消す。`task` は必須 |
| `GET /api/llm/records/tasks` | LLM records があるタスクの一覧 |
| `GET /api/llm/records/by-model` | モデルごとのトークンの集計。`task` が要る |
| `GET /api/llm/records/{id}` | LLM record 一つの詳細 |
| `GET /api/tokens/daily` | 日ごとのトークンの使用量。日付は UTC。`days` で日数を決め、既定は 30 |
| `GET /api/tokens/conversations` | 会話ごとのトークンの集計 |
| `GET /api/tokens/usage` | プロファイルごとの使用量。全期間の合計と、日ごとの内訳 |
| `GET /api/commands` | Tool runs の一覧 |
| `GET /api/commands/stats` | ツールごとの呼び出しの件数。一覧と同じ絞り込みで数える |

## エージェントと道具

プロンプトと道具の調整は[「Agents: プロンプトと道具を調整する」](../extend/agents.md)と[「Skills、MCP、Tools: 道具を足す」](../extend/skills-mcp-tools.md)にある。

| 経路 | 働き |
|---|---|
| `GET /api/agents` | エージェントの一覧 |
| `POST /api/agents` | カスタムのエージェントを作る。キー、名前、説明を渡す |
| `GET /api/agents/{key}` | エージェント一つの設定とプロンプト |
| `PATCH /api/agents/{key}` | 名前や説明を直す |
| `DELETE /api/agents/{key}` | エージェントを消す |
| `PUT /api/agents/{key}/config` | エージェントの設定を保存する |
| `PUT /api/agents/{key}/prompt` | プロンプトの新しいバージョンを保存する。`Template` と `Note` を渡し、バージョンの番号が返る |
| `POST /api/agents/{key}/prompt/reset` | プロンプトを、組み込みのバージョンに戻す |
| `GET /api/agents/{key}/prompts` | プロンプトのバージョンの一覧 |
| `GET /api/agents/{key}/variables` | プロンプトに差し込める変数の一覧 |
| `POST /api/agents/{key}/prompt/preview` | 変数を差し込んだ結果を見る |
| `PUT /api/agents/{key}/wrapup` | Wrap-up prompt を保存する |
| `POST /api/agents/{key}/wrapup/reset` | Wrap-up prompt を、組み込みの文に戻す |
| `PUT /api/agents/{key}/wrapup/task-timeout` | Task timeout wrap-up を保存する |
| `POST /api/agents/{key}/wrapup/task-timeout/reset` | Task timeout wrap-up を、組み込みの文に戻す |
| `GET /api/agents/{key}/triggers` | エージェントのトリガーの一覧 |
| `POST /api/agents/{key}/triggers` | トリガーを作る |
| `PATCH /api/triggers/{id}` | トリガーを直す |
| `DELETE /api/triggers/{id}` | トリガーを消す |
| `GET /api/agents/{key}/visibility` | エージェントに見せる MCP とスキル |
| `PUT /api/agents/{key}/visibility` | 見せる MCP とスキルを、丸ごと置き換える |
| `GET /api/tools` | 道具の一覧。組み込みと、自分で作ったもの |
| `PUT /api/tools/{key}` | 組み込みの道具の設定を直す |
| `POST /api/tools/{key}/reset` | 道具の設定を、組み込みの状態に戻す |
| `POST /api/tools/custom` | カスタムの道具を作る |
| `POST /api/tools/custom/test` | 保存していない定義を、一回だけ走らせる。`kind`、`exec`、`params` を渡す |
| `PUT /api/tools/custom/{key}` | カスタムの道具を直す |
| `DELETE /api/tools/custom/{key}` | カスタムの道具を消す |
| `GET /api/mcp` | MCP サーバーの一覧 |
| `POST /api/mcp` | MCP サーバーを保存する。新しく足して、有効なときだけ、その場でツールを探す（更新では探さない） |
| `DELETE /api/mcp/{id}` | MCP サーバーを消す |
| `GET /api/mcp/{id}/tools` | サーバーが持つツールの一覧 |
| `POST /api/mcp/{id}/refresh` | ツールの一覧を、探し直す |
| `GET /api/skills` | スキルの一覧 |
| `POST /api/skills` | スキルを作る |
| `POST /api/skills/upload` | スキルを zip で上げる。`overwrite=true` で、同じ名前を置き換える |
| `DELETE /api/skills/{name}` | スキルを消す |
| `GET /api/skills/missing` | エージェントが求めたのに、なかったスキルの名前 |
| `GET /api/skills/{name}/usage` | スキルの使われ方 |
| `PUT /api/skills/{name}/meta` | スキルの説明などを直す |
| `POST /api/skills/{name}/dirs` | スキルの中に、ディレクトリを作る |
| `GET /api/skills/{name}/files` | スキルのファイルの一覧 |
| `GET /api/skills/{name}/files/{file...}` | ファイルを読む |
| `PUT /api/skills/{name}/files/{file...}` | ファイルを書く |
| `DELETE /api/skills/{name}/files/{file...}` | ファイルかディレクトリを消す |
| `GET /api/visibility/{kind}/{id}` | そのリソース（MCP など）を見られるエージェント |
| `POST /api/visibility/toggle` | エージェントに、リソースを見せるか隠すかを切り替える |
| `GET /api/visibility/skill/{name}` | そのスキルを見られるエージェント |
| `POST /api/visibility/skill/toggle` | エージェントに、スキルを見せるか隠すかを切り替える |

## ツールの傍受と承認

ルールと承認は[「Intercept rules: ツールの実行を止めて確かめる」](../safety/intercept-rules.md)と[「Approvals: 承認を待つ要求に答える」](../safety/approvals.md)にある。承認待ちへの答えは `decision` に `allowed` か `denied` を渡す。

| 経路 | 働き |
|---|---|
| `GET /api/intercept/rules` | Intercept rules の一覧 |
| `POST /api/intercept/rules` | ルールを足す |
| `PUT /api/intercept/rules/{id}` | ルールを直す |
| `DELETE /api/intercept/rules/{id}` | ルールを消す |
| `POST /api/intercept/rules/{id}/toggle` | ルールのオンとオフを切り替える |
| `GET /api/intercept/pending` | 承認待ちの要求の一覧 |
| `GET /api/intercept/pending/{id}` | 承認待ちの要求一つ |
| `POST /api/intercept/pending/{id}/decide` | 承認待ちの要求に答える |
| `GET /api/intercept/history` | 判定の履歴 |
| `GET /api/intercept/history/{id}` | 判定一つの詳細 |
| `GET /api/intercept/history/{id}/execution` | 判定のあとに実行された、元の呼び出しと結果 |
| `GET /api/intercept/task/{taskID}` | タスクごとの判定の一覧 |
| `GET /api/intercept/tool-config` | 傍受する範囲（ツール）の設定 |
| `PUT /api/intercept/tool-config` | 傍受する範囲を保存する |
| `GET /api/intercept/judge` | モデルによる判定の設定 |
| `PUT /api/intercept/judge` | モデルによる判定の設定を保存する |
| `GET /api/audit` | タスクのガードが残した、監査の記録と、その帰属。`task` を取る |

## 通知

宛先と配信は[「Notifications: 結果を外へ知らせる」](../extend/notify.md)にある。

| 経路 | 働き |
|---|---|
| `GET /api/notify/meta` | 通知の種類などの選択肢 |
| `GET /api/notify/channels` | 通知の宛先（チャネル）の一覧 |
| `POST /api/notify/channels` | チャネルを作る |
| `PATCH /api/notify/channels/{id}` | チャネルを直す |
| `DELETE /api/notify/channels/{id}` | チャネルを消す |
| `POST /api/notify/channels/{id}/test` | 試しの通知を送る |
| `GET /api/notify/deliveries` | 配信の履歴 |
| `POST /api/notify/deliveries/{id}/retry` | 失敗した配信を、やり直す |

## 設定と作業ファイル

設定のキーは[「設定キーの一覧」](settings.md)、画面は[「System settings: 全体の既定値」](../system/settings.md)、作業ファイルは[「Workspace: 作業ファイルを扱う」](../system/workspace.md)にある。

| 経路 | 働き |
|---|---|
| `GET /api/settings` | 全体の設定を読む |
| `PUT /api/settings` | 設定を書く。渡したキーだけが変わる |
| `POST /api/settings/web-search/test` | Web 検索の設定を試す |
| `POST /api/settings/python/detect` | Python のパスを探し直して保存する |
| `GET /api/workspace/list` | ディレクトリの中身 |
| `GET /api/workspace/read` | ファイルを読む |
| `POST /api/workspace/write` | ファイルを書く |
| `POST /api/workspace/mkdir` | ディレクトリを作る |
| `DELETE /api/workspace/delete` | ファイルかディレクトリを消す |
| `GET /api/workspace/download` | ダウンロードする |
| `POST /api/workspace/upload` | アップロードする |
| `POST /api/gc` | 何もしない。ソースのコメントでは、まだ実装されていない |

## 知っておくこと

- トークンなしで呼べる経路は、`GET /api/auth/status`、`POST /api/auth/init`、`POST /api/auth/login`、`GET /api/health` の四つだけである。`POST /api/auth/change-password` は、ハンドラー自身がトークンを調べ、なければ 401 を返す。画面の静的ファイルも認証なしで返る。
- トークンは `Authorization: Bearer`、Cookie の `artex_token`、`?token=` のどれでも渡せる。`?token=` は URL に残るので、`curl` では使わない。
- 所見には、番号が二種類ある（`id` と `finding_id`）。所見を一件ずつ扱う経路（`/api/exploration/findings/{id}` の下のすべて）と書き出しには、`finding_id` を渡す。
- `POST /api/assets` は、資産のブロックのルールを通らない（[「Asset blocking: 触れてはいけない対象を除く」](../assets/blocking.md)）。
- `PUT /api/settings` は、存在しないキーに、エラーを返さない。無視して、設定の全体を返す。
- 誤りの文言はサーバーの出力の言語に翻訳されるが、翻訳の表にないものはソースの原文のまま出る（多くは英語で、韓国語や中国語のものもある）。
- `POST /api/gc` は、何もしない。
- 本書で入出力を確かめたのは、各章で触れた経路である。ほかの説明はソースから読み取ったものである。
