# 設定キーの一覧

`PUT /api/settings` に、存在しないキーを渡してみた。エラーにならず、いまの設定が全部返った。綴りを間違えても、気づく手がかりがない。

```console
$ curl -s -X PUT -H "Authorization: Bearer $TOKEN" \
    -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/settings -d '{"unknown_key":1}' \
    | jq -c '{workers,task_concurrency_limit}'
{"workers":3,"task_concurrency_limit":5}
```

画面の「System settings」の値のほとんどはこの一つの経路で読み書きする（送信キーはブラウザの中だけに保存される。表示の言語は、ブラウザの中に保存するほか、`output_language` にも書かれる。Python のパスは、`POST /api/settings/python/detect` でも書かれる）。読むときのキーは 22 個で、書くときのキーも 22 個だが、鍵の二つだけが違う。鍵は、読むときは保存済みかどうか（`brave_key_set`、`tavily_key_set`）だけが返り、書くときは `brave_search_api_key`、`tavily_search_api_key` に値を渡す。省くか `null` を渡すと、保存した鍵は変わらず、空の文字列を渡すと消える。応答は `GET` と同じ、設定の全体である。渡したキーだけが変わる（例外は、下で述べる同時実行の上限である）。

画面のカードごとの説明は [「System settings: 全体の既定値」](../system/settings.md)にある。

## キーの一覧

「既定」はデータベースに何も保存されていないときの値で、ソースで確かめた。「効くとき」は保存してから、変更が働くまでの間である。

| キー | 既定 | 効くとき | 働き |
|---|---|---|---|
| `output_language` | `en`。`ARTEX_LANG` があれば、その値。なければ `config.json` の `language` | すぐ | 画面と、エージェントの報告、要約、返答の言語。`en`、`ko`、`zh`、`es` |
| `traffic_capture` | `false` | エージェントの作り直し | 通信を記録する |
| `agent_traffic_binding` | `false` | 次のラウンドから | 所見が登録されたときに、記録した通信を自動で結びつける |
| `llm_record` | `false` | すぐ | LLM の要求と応答を記録する |
| `web_search_enabled` | `false` | エージェントの作り直し | Web 検索のマスタースイッチ |
| `web_search_backend` | `ddgs` | エージェントの作り直し | 検索の元。`ddgs`、`brave-free`、`tavily`、`deepseek`。保存のときには検証されない |
| `brave_key_set` | `false` | なし | Brave の鍵が保存済みか。読み取り専用 |
| `tavily_key_set` | `false` | なし | Tavily の鍵が保存済みか。読み取り専用 |
| `web_search_proxy` | 空 | エージェントの作り直し | 検索だけの出口のプロキシ。`http`、`https`、`socks5` |
| `global_proxy` | 空 | エージェントの作り直し | すべてのエージェントの出口のプロキシ。空なら直接つなぐ。不正な値は 400 になる |
| `python_interpreter` | 空。起動のときに、見つかった Python のパスが入る | 次のスクリプトの実行から | `script` 型のカスタムツールが使う Python のパス。空のままだと、実行のたびに探すだけで、保存はしない。`POST /api/settings/python/detect` で探して保存できる |
| `workers` | `3` | 次に始まるタスクから | 一つのタスクで動かすワーカーの数。1 以上 |
| `task_concurrency_enabled` | `false` | すぐ | 同時に動かすタスクの数を、制限する |
| `task_concurrency_limit` | `5` | すぐ | 同時に動かすタスクの上限。スイッチがオンのときだけ働く |
| `llm_pool_enabled` | `false` | エージェントの作り直し | LLM のローテーション（フェイルオーバー） |
| `llm_pool_bind_fallback` | `false` | エージェントの作り直し | 割り当てたプロファイルが失敗したときも、プールに戻す。プールがオンのときだけ働く |
| `constraints_inject_planner` | `true` | 次のラウンドから | タスクの制約を、プランナーのプロンプトに足す |
| `constraints_inject_worker` | `true` | 次のラウンドから | タスクの制約を、ワーカーのプロンプトに足す |
| `noa_compaction` | `false` | 次に始まる実行から | 実験機能。モデルによる、会話の圧縮 |
| `notify_enabled` | `true` | すぐ | 通知の全体のスイッチ |
| `notify_public_base_url` | 空 | すぐ | 通知の本文に入る、画面へのリンクの外部の宛先。`http://` か `https://` で始める。末尾の `/` は削られる |
| `notify_digest_interval_min` | `30` | すぐ | 通知をまとめて送る間隔（分）。1 から 1440 |

「エージェントの作り直し」は保存すると、LLM の設定が有効であれば、ARTEX が自動で行う。

## 入力の検証

範囲の外の値を渡したときの応答を、実機で確かめた。

| 渡した値 | 応答 |
|---|---|
| `{"workers":0}` | `{"error":"워크 에이전트 수는 1 이상이어야 합니다"}`。翻訳されずに、韓国語の原文のまま出る。ワーカーの数は 1 以上でなければならない、という意味 |
| `{"notify_digest_interval_min":0}` と `1441` | `{"error":"The summary interval must be between 1 and 1440 minutes"}` |
| `{"notify_public_base_url":"ftp://example.com"}` | `{"error":"The link base address must start with http:// or https://"}` |
| `{"output_language":"ja"}` | `{"error":"Unsupported language (must be one of en·ko·zh·es)"}` |
| `{"task_concurrency_limit":0}`（スイッチがオン） | エラーにならず、`5` になる |
| 存在しないキー | エラーにならず、無視される |

`output_language` には、日本語がない。画面の文字も、エージェントの報告の言語も、日本語にはならない（[「System settings: 全体の既定値」](../system/settings.md)）。

同時実行の上限には、癖がある。スイッチがオフのあいだ、`task_concurrency_limit` は、保存した値にかかわらず `5` と返る。上限を決めてからオフにして、上限を指定せずにオンに戻すと、前の値ではなく `5` に戻った。

## 知っておくこと

- 読み書きは、`GET /api/settings` と `PUT /api/settings` が中心である（Python のパスを探して保存する `POST /api/settings/python/detect` もある）。渡したキーだけが変わる。ただし、`task_concurrency_enabled` だけを `true` にして送ると、保存してあった `task_concurrency_limit` が `5` に上書きされる（上の同時実行の上限の癖）。応答は設定の全体である。
- 存在しないキーはエラーにならず、無視される。保存したあとで、`GET` で確かめる。
- `traffic_capture` と `llm_record` の既定はオフである。LLM の記録も、通信の記録も、使うなら、オンにする。
- 鍵は読み出せない。保存済みかどうかだけが分かる。
- エラーの文言はサーバーの出力の言語に翻訳されるが、翻訳の表にないものはソースの原文のまま出る。`workers` のエラーがその例で、韓国語のまま出る。
