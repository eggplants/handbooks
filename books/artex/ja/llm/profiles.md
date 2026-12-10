# LLM プロファイル: モデルごとの接続

stub-broken のカードに、赤い「Circuit tripped · 1s」が出た。ARTEX が、このプロファイルを当面は使わないと決めて、切り替えの対象から外した印である。もう一つのカードには、星が点いていて、緑の「Healthy」が出ている。

![LLM のページ。左の stub-primary は星が点いて Healthy と出ている。右の stub-broken には、赤い Circuit tripped · 1s が出ている](../images/screen-llm-tripped.png)

最初の一つを登録する手順は、[「LLM: モデルへの接続を登録する」](../basics/llm.md)にある。このページはそこで触れなかった欄と、カードの読み方と、API を説明する。

## カードの読み方

カードの上の段には左から、有効かどうかを示す星、名前、形式（`OPENAI` など）、状態のバッジが並ぶ。次の段はモデルの名前で、その下に、キーの末尾のヒントと、レート制限（`0/s · 0/min`）が出る。下の段のボタンは有効なら「Active」、そうでなければ「Set active」で、右はごみ箱である。カードを押すと、編集のシートが開く。

状態のバッジは四つある。

| バッジ | 意味 |
|---|---|
| Healthy | 問題なし |
| Degraded · N failures | 失敗が N 回続いている。まだ、切り離されてはいない |
| Circuit tripped · 残り時間 | 失敗が続いて、ARTEX が切り離した。残り時間のあいだは、切り替えの対象から外れる |
| No key | API キーが空で、呼び出せない |

Circuit tripped の動きは、[「プール、リトライ、レート制限」](pool.md)で説明する。

## 登録の画面の残りの欄

「New」を押したシートは、Name、Format、Model、Base URL、API Key のほかに、次の欄を持つ。シートの下のほうにある欄も、ここに挙げる。

![New model profile のシートの上から三分の二。Proxy、Custom session header、API Key、レート制限とコンテキストウィンドウ、Rotation priority、Exclude from rotation、Streaming output の欄が並び、下に Test connection と Create のボタンがある](../images/screen-llm-new-profile.png)

| 欄 | 内容 |
|---|---|
| Proxy (optional) | この接続だけが通るプロキシ。`http`、`https`、`socks5` が使える。`socks5://user:pass@host:port` のように、ユーザー名とパスワードも書ける（特殊な文字は URL エンコードする）。空なら直接つなぐ。標的への通信は、このプロキシを通らない |
| Custom session header (optional) | 入れた名前の HTTP ヘッダーを、すべての要求に付ける。値は、呼び出したセッションの ID で、チャットなら `conv-12`、ワーカーなら `exp3-worker-i87` のような文字列になる。セッションの ID でプロンプトキャッシュや振り分けを決めるゲートウェイのための欄 |
| Rate limit per second、Rate limit per minute | 呼び出しの回数の上限。0 は無制限。同じプロファイルを使うすべてのエージェントで共有する |
| Context window (K) | モデルが一度に扱えるトークン数を、千の単位で入れる。0 は 200K で、32 未満は 32 に引き上げられ、上限は 1000（100 万）。大きく入れすぎると、会話の圧縮が始まらない |
| Rotation priority | 大きいほど先に選ばれる。有効なプロファイルは、この値にかかわらず先頭になる。同じ値のプロファイルは、交代で先頭に来る |
| Exclude from rotation | オンにすると、切り替え先として使われない。エージェントやタスクが名前で指定したときには使える。高価なプロファイルを、特定のエージェントのために取っておく使い方がある |
| Streaming output · streaming | 既定はオン。ストリーミングで動き、実行中の進み具合とトークン数が見える。オフにすると、非ストリーミング（`stream: false`）で、応答が一度に返る。SSE の実装が壊れたゲートウェイ（空のフレーム、thinking 欄のないフレーム）の回避になるが、実行中の進み具合は見えなくなる |
| Output cap · max tokens | 一度の応答で生成するトークン数の上限で、毎回の要求に付く。0（既定）なら、この欄を送らず、サーバーの既定に任せる。「Context window」が、モデルの総量なのとは別である |
| Cap field name | 上限を入れる欄の名前。`max_tokens`（既定）か `max_completion_tokens`。OpenAI の推論モデル（o シリーズと GPT-5）は、`max_completion_tokens` だけを受け付ける。選べるのは OpenAI 形式のときだけで、Anthropic 形式は `max_tokens`、Responses API は `max_output_tokens` に決まっている |
| Thinking switch · thinking.type | `Don't send (default)`、`Off`、`On` から選ぶ。thinking の欄を送るかを決める。MiniMax のように、この欄に対応しないモデルでは、送らない設定にする。次の欄とは独立している |
| Reasoning effort · reasoning_effort | OpenAI の `reasoning_effort` と、Anthropic の `output_config.effort`。thinking の欄を持たず、effort だけで推論を有効にするインターフェースがあるため、独立して入れられる（`low`、`medium`、`high`、`xhigh`、`max`） |

シートの最後の「Retry override」では、接続のリトライ、空の応答のリトライ、同じ提供元の安全な窓のリトライを、このプロファイルだけ上書きできる。空欄なら、全体の値に従う。回数に -1 を入れると、その層のリトライを止める。間隔を入れると、指数ではなく固定の間隔になる。ブレーカーと、意図の再実行は、プロセスに一つなので、全体の設定の画面でしか変えられない。

## 接続の試験とモデルの一覧

「Test connection」は、API の `POST /api/llm/test` を呼ぶ。つながれば、かかった時間と、モデルの短い返事が返る。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/llm/test \
    -d '{"provider":"openai","model":"stub-model","base_url":"http://llm:9000/v1","api_key":"stub-key","streaming":false}'
{"latency_ms":2,"model":"stub-model","ok":true,"reply":"stub: acknowledged"}
```

つながらなければ、相手の応答がそのまま `error` に入る。常に 402 を返すスタブの宛先では、次のようになった。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/llm/test \
    -d '{"provider":"openai","model":"stub-model","base_url":"http://llm:9000/fail402/v1","api_key":"stub-key","streaming":false}'
{"error":"openai: status 402: {\"error\": {\"message\": \"stub: forced failure 402\", \"type\": \"stub_error\"}}","ok":false}
```

形式の名前は `provider` で渡す。`format` と書くと、読まれずに、`anthropic` として試される。検証では `format` で渡したところ、`anthropic: status 404` が返った。保存したプロファイルを試すときは、`profile_id` を渡して、`api_key` を空にすれば、保存してあるキーが使われる。

Model の欄の右の更新のボタンは、`POST /api/llm/models` を呼ぶ。同じ `provider`（`openai` か `anthropic`）、`base_url`、`api_key` を渡して、モデルの名前の一覧が返る。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/llm/models \
    -d '{"provider":"openai","base_url":"http://llm:9000/v1","api_key":"stub-key"}'
{"models":["stub-model"],"ok":true}
```

## API でプロファイルを扱う

| 操作 | ルート |
|---|---|
| 一覧 | `GET /api/llm/profiles` |
| 作成と更新 | `POST /api/llm/profiles` |
| 削除 | `DELETE /api/llm/profiles/{id}` |
| 有効にする | `POST /api/llm/profiles/active` に `{"id":1}` を渡す |

作成の本文は一覧で読める項目と同じ名前を使い、`api_key` を足したものである。応答には、できたプロファイルの番号が入る。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/llm/profiles \
    -d '{"name":"doc-sample","format":"openai","model":"stub-model","base_url":"http://llm:9000/v1","api_key":"stub-key-sample","priority":1,"rate_per_minute":30,"context_window_k":128,"max_tokens":4096,"max_tokens_field":"max_completion_tokens","thinking_type":"disabled","reasoning_effort":"low"}'
{"id":3}
```

一覧には、`api_key` は出ない。末尾のヒント（`api_key_hint`）だけが返る。書かなかった項目は既定の値で入る。`streaming` を省いたこのプロファイルは `true` になった。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/llm/profiles \
    | jq -c '.profiles[] | select(.name=="doc-sample")'
{"id":"3","name":"doc-sample","format":"openai","base_url":"http://llm:9000/v1","model":"stub-model","api_key_hint":"…mple","rate_per_second":0,"rate_per_minute":30,"context_window_k":128,"thinking_type":"disabled","reasoning_effort":"low","is_default":false,"priority":1,"pool_exclude":false,"streaming":true,"max_tokens":4096,"max_tokens_field":"max_completion_tokens","session_header_key":"","retry":{"connect":{"attempts":0,"interval_ms":0},"empty":{"attempts":0,"interval_ms":0},"stream":{"attempts":0,"interval_ms":0}}}
```

`is_default` が、有効なプロファイルの印である。有効なプロファイルは消せない。

```console
$ curl -s -X DELETE -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/llm/profiles/1
{"error":"The currently active LLM configuration cannot be deleted. Activate a different configuration first"}
```

## タスクとエージェントに割り当てる

有効なプロファイルは全体で一つだが、タスクやエージェントごとに、別のものを使わせることもできる。呼び出しのたびに、使うプロファイルは次の順で決まる。

1. エージェントに結びつけたプロファイル（`agent_binding`）。
2. タスクに指定した、順序つきのプロファイルの列（`task_chain`）。
3. 有効なプロファイル（`global_profile`）。
4. 環境変数で渡した設定（`environment`）。

エージェントの結びつけと、有効なプロファイルは、使えない（キーが空、設定が不正）ときに、次の候補へ進む。タスクの列は使えなくても、その結果が返る。ただし、列の中のプロファイルが、残高や割り当ての枯渇（402 など）で失敗したときは、次のプロファイルへ進む（画面では「Backup」と出る。ソースの読みによる）。

タスクの画面の上には、「Follow default configuration」のボタンがある。押すと、「Task LLM configuration chain」のポップオーバーが開き、検索欄から、プロファイルを足せる。プロファイルを一つも指定しなければ、そのタスクはエージェントの結びつけか、有効なプロファイルに従う。変更は次の LLM の呼び出しから効く。

![Task LLM configuration chain のポップオーバー。LLM プロファイルを検索して足す欄と、Close と Save のボタンがある](../images/screen-task-llm-chain.png)

タスクを作るときは、`llm_profile_ids`（順序つきの列）か、`llm_profile_id`（一つ）を渡す。作ったあとは、`PUT /api/tasks/{id}/llm` に、`llm_profile_ids` と `active_llm_profile_id` を渡して変える。いま、どのプロファイルが使われるかは、`GET /api/tasks/{id}/llm/resolution` で読める。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/tasks/31/llm/resolution | jq -c .worker
{"profile_id":1,"name":"stub-primary","format":"openai","model":"stub-model","source":"global_profile","available":true}
```

応答は `mainagent`、`planner`、`worker` の三つの役ごとに、`source` と、使えるかどうか（`available`）を返す。この例では結びつけも列もないので、有効なプロファイルが選ばれて、`source` は `global_profile` になった。

## 知っておくこと

- 新しく作ったプロファイルは、自動では有効にならない。有効なプロファイルを保存し直すと、エージェントには、再起動なしで、次の呼び出しから反映される。
- API キーはデータベースに、そのままの文字列で入る。画面と API は末尾のヒントしか返さない。
- 「Custom session header」を入れると、セッションの ID が、そのまま提供元のゲートウェイに渡る。
