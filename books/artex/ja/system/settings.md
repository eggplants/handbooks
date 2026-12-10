# System settings: 全体の既定値

ここのスイッチは押してすぐに効くものと、次に始まる実行から効くものと、エージェントを作り直してから効くものに分かれる。同じ画面の同じ見た目のカードなのに、効き方が違う。何がいつ効くかを先に知っておくと、動いているタスクの途中でスイッチを触るときに迷わない。

サイドバーの「System settings」を開くと、カードが二列に並ぶ。設定の値のほとんどは `GET /api/settings` で読めて、`PUT /api/settings` で書ける。Brave と Tavily の鍵は書くだけで読み出せない（保存済みかどうかだけが返る）。送信キーはブラウザの中だけに保存され、API を通らない。表示の言語はブラウザの中に保存するほか、`output_language` にも書かれる。検証環境の値は次のとおりだった。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/settings | jq -c .
{"agent_traffic_binding":false,"brave_key_set":false,"constraints_inject_planner":true,"constraints_inject_worker":true,"global_proxy":"","llm_pool_bind_fallback":false,"llm_pool_enabled":false,"llm_record":true,"noa_compaction":false,"notify_digest_interval_min":30,"notify_enabled":true,"notify_public_base_url":"","output_language":"en","python_interpreter":"/usr/local/bin/python3","task_concurrency_enabled":false,"task_concurrency_limit":5,"tavily_key_set":false,"traffic_capture":true,"web_search_backend":"ddgs","web_search_enabled":false,"web_search_proxy":"","workers":3}
```

キーごとの意味は [「設定キーの一覧」](../appendix/settings.md)にまとめた。このページは画面のカードの順に、何を決めるかを説明する。

## いつ効くか

ソースのコメントと画面の説明から読み取ると、変更の効き方は、次の三通りである。

| 効き方 | 該当する設定 |
|---|---|
| 保存の直後から効く（次の読み出しから） | 行動制約の注入、通知の三つの設定、表示の言語、`llm_record`、タスクの同時実行の上限 |
| あとから始まる実行やタスクから効く | 実験機能の `noa_compaction`（実行ごとに一度読む）、ワーカーの数（次に始まるタスクから）、自動の通信の結びつけ（次のラウンドから） |
| エージェントを作り直してから効く | 通信の記録、グローバルプロキシ、Web 検索、LLM のローテーション |

「作り直す」と言っても、画面の操作は同じで、保存を押すだけである。LLM の設定が有効であれば、ARTEX がエージェントを自動で作り直す。

## Version and Updates

現在のバージョンと、実行の方式（Docker か、単体のプログラムか）が出る。更新の確認と、更新の実行、一つ前のバージョンへの戻しも、このカードにある。

![Version and Updates のカード。Current version に 0.3.15-global.1、linux/amd64、Docker のバッジが並び、その下に、GitHub に接続できなかったという赤いエラーと、Check for updates と Update now のボタンがある](../images/screen-settings-update.png)

赤いエラーは、検証環境が外に出られないために出た。この更新の仕組みは global 版ではそのままでは使えない。理由と、実際の更新の手順は、[「更新: 自己更新とロールバック」](../ops/update.md)で説明する。

## Traffic Capture

オンにすると、ワーカーが実行するコマンドの HTTP の通信が、記録用のプロキシを通って保存される（ブラウザのツールにも、ソースの上では、同じ設定が渡る）。環境変数に従わないコマンドと、HTTP でない通信は、記録されない（[「Traffic: 通信を記録して証拠にする」](../results/traffic.md)）。同時に、`traffic_search`、`traffic_get`、`traffic_blob` の三つのツールと、プロキシの設定が、エージェントに渡る。プロンプトにも、プロキシの説明が入る。オフ（既定）のあいだは通信を記録せず、エージェントにプロキシの設定も、通信のツールも渡さない。プロンプトにも、プロキシに関する文は入らない。切り替えると、エージェントが作り直される。

記録の読み方と使い方は、[「Traffic: 通信を記録して証拠にする」](../results/traffic.md)で説明した。

![System settings の左の列。上から、Traffic Capture（オン）、Automatic Agent Traffic Binding（オフ）、Global Proxy（未設定）のカードが並ぶ](../images/screen-settings-traffic.png)

## Automatic Agent Traffic Binding

既定はオフである。オンにすると、所見が登録されたときに走るレポートのエージェントが、記録済みの HTTP の要求と応答を突き合わせて、関係する通信を所見に結びつけてから、レポートを書く。パケットを調べて、ツールを余計に呼ぶので、トークンを多く使う。通信が TCP のとき、パケットが記録されていないとき、該当する通信がないときも、レポートは普通に書ける。通信の記録、手で結びつけること、保存済みの証拠を見ることには、影響しない。次のラウンドのエージェントから効き、オフにすると、新しい自動の結びつけは、すぐに断られる。

本書ではこの自動の結びつけを動かしていない。

## Global Proxy

すべてのエージェントの宛先への通信を、このプロキシ経由で出す（送信元の IP を隠したり、中継のサーバーを使ったりするため）。`http`、`https`、`socks5` が使え、`user:pass@` で認証を付けられる。空なら、直接つなぐ。

通信の記録がオンのときは、このプロキシが記録用のプロキシの上流になる。通信はまず保存され、そのあとで、このプロキシを通って出る。記録がオフのときは、エージェントの bash と WebFetch に、環境変数として直接渡される。Web 検索のプロキシ、LLM のプロキシとは独立している。

画面に、注意書きが出る。記録をオフにしたときの `socks5` は、コマンドラインのツールが `ALL_PROXY` を読むかどうかに左右される。`curl` は読むが、読まないツールもある。主に `socks5` を使うなら、記録をオンにする。その経路では、MITM のプロキシが自分で接続を作るので、ツールが気づかなくても、確実に効く。

値の誤りは保存のときに断られる。エラーの文は中国語である。

```console
$ curl -s -X PUT -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/settings -d '{"global_proxy":"ftp://x"}'
{"error":"不支持的代理协议 \"ftp\"(用 http、https 或 socks5)"}
$ curl -s -X PUT -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/settings -d '{"global_proxy":"nonsense"}'
{"error":"代理 \"nonsense\" 缺少协议(用 http://、https:// 或 socks5://)"}
```

意味は「対応しないプロキシのプロトコル `ftp`（`http`、`https`、`socks5` を使う）」と、「プロキシ `nonsense` にプロトコルがない」である。本書の検証環境は外に出られないので、実際のプロキシを通した動きは、試していない。

## Behavior Constraint Injection

タスクの「Behavior Constraints」（許可と禁止の項目）を、エージェントのシステムプロンプトに足す。「現在のポートだけを試す」「総当たりはしない」のような、探索の範囲を絞る文がエージェントに届く。プランナーとワーカーのそれぞれについて、注入をオンにするかを選べる。どちらも既定でオンである。保存した次のラウンドから効き、エージェントを作り直す必要はない。オフにすると、そのエージェントは、制約を見なくなる。

制約の書き方は [「タスクを作る: 目標、スコープ、制約」](../tasks/create.md)で説明した。

## Experimental Features

検証の途中で、既定はオフである。いまあるのは、「noa context compression」の一つである。長い会話の履歴を、モデルが直接圧縮する（norma v0.4.0）。オンにすると、プランナー、ワーカー、メインのエージェント、会話の四種類が、組み込みの圧縮の代わりに、noa に文脈を渡す。圧縮の生の出力はデータのディレクトリの `noa/<セッションの ID>/` に残り、あとで確かめられる。タスクの作業のディレクトリには置かれない。実行ごとに一度だけ読むので、あとから始まる実行から効く。画面の説明はエージェントの動きや安定性に影響することがあるので、影響を理解してからオンにするよう求めている。

## Web Search

エージェントが `web_search` を使えるかを決める、マスタースイッチと、検索の元の設定である。マスタースイッチがオンのときだけ、各エージェントの設定で、`web_search` を個別にオンにできる（Agents の「Web search」）。返すのは、タイトル、リンク、要約だけで、本文は取りに行かない。本文は、WebFetch が受け持つ。

![System settings の右の列。上から、Web Search（オフ）、Custom scripts の Python interpreter、Task parallelism の Worker agent count、Display language のカードが並ぶ](../images/screen-settings-misc.png)

検索の元は四つから選ぶ。

| 元 | キー | 備考 |
|---|---|---|
| DuckDuckGo（`ddgs`） | 不要 | 既定。無料 |
| Brave | Brave Search API Key | 無料枠は月に約 2,000 回。キーを保存するまで、検索のツールはオンにならない |
| Tavily | Tavily Search API Key | キーを保存するまで、検索のツールはオンにならない |
| DeepSeek（公式） | なし | 有効な LLM の設定をそのまま使う |

DeepSeek を選ぶときは、条件がある。公式の DeepSeek のモデルだけが使え、LLM の設定が `anthropic` の形式でなければならない（OpenAI 形式のエンドポイントは、サーバー側の検索に対応しない）。ほかの元と違い、検索を DeepSeek のサーバーが実行する。検索のたびに、モデルの呼び出しが一回余計に増え、トークンの費用がかかる。検索の要求は下の出口のプロキシを通らず、通信の記録にも入らない。条件を満たしているかは、画面が確かめないので、自分で確かめる。

「Egress proxy」は検索の宛先に届くためだけの独立したプロキシである。通信を記録する MITM のプロキシとは関係がない。「Search Test」を押すと、いまの設定（元、プロキシ、キー）で「test」を一度検索して、動くかを確かめる。API は `POST /api/settings/web-search/test` である。外に出られない検証環境では、次のとおり失敗した。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/settings/web-search/test -d '{}'
{"backend":"ddgs","error":"Post \"https://html.duckduckgo.com/html/\": dial tcp: lookup html.duckduckgo.com on 127.0.0.11:53: server misbehaving","ok":false}
```

`ddgs` は、`https://html.duckduckgo.com/html/` へ POST する。検索の元の値は保存のときに検証されない。`web_search_backend` に `bing` を入れても、そのまま受け入れられた。本書では、検索の本番の動作は試していない。

## Custom scripts · Python interpreter

`script` 型のカスタムツールが使う Python のインタープリターである。起動のときに自動で見つけて（`python3` を優先）、データベースに保存する。venv の絶対パスや、特定のバージョンを入れて固定してもよい。空なら、実行のときに自動で見つける。「Detect again」で、もう一度探し直す。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/settings/python/detect -d '{}'
{"python_interpreter":"/usr/local/bin/python3"}
```

値は保存のときに検証されない。存在しないパス（`/nonexistent/python`）も、そのまま受け入れられた。誤りは `script` のツールを走らせたときに出る。試し実行の応答は次のとおりで、失敗しているのに、`is_error` は `false` のままだった。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/tools/custom/test \
    -d '{"kind":"script","exec":{"code":"print(1)","timeout_ms":5000},"params":{}}'
{"is_error":false,"output":"\n[exit: fork/exec /nonexistent/python: no such file or directory]"}
```

## Task parallelism · Worker agent count

一つのタスクで、並列に動かすワーカーの数である。既定は 3 で、増やすほど、同時に多く探索して、多く消費する。変更はそのあとに始まるタスクから効く。動いているタスクは変わらない。

```console
$ curl -s -X PUT -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/settings -d '{"workers":0}'
{"error":"워크 에이전트 수는 1 이상이어야 합니다"}
```

エラーは「ワーカーのエージェントの数は 1 以上でなければならない」という意味の韓国語である。タスクどうしの同時実行の上限はこのカードではなく、Tasks の一覧の「Concurrency settings」で決める（[「一時停止、再開、削除、アーカイブ」](../tasks/control.md)）。

## Display language

画面の文字と、エージェントが書くレポート、要約、チャットの返答の言語を決める。保存を押す必要はなく、すぐに効く。選べるのは、`en`、`ko`、`zh`、`es` の四つだけで、日本語はない。画面の言語はこのブラウザだけに保存される。ブラウザを変えたり、サイトのデータを消したりすると、選び直す。エージェントの出力の言語はサーバーに保存されて、どのブラウザからでも同じになる。

```console
$ curl -s -X PUT -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/settings -d '{"output_language":"ja"}'
{"error":"Unsupported language (must be one of en·ko·zh·es)"}
```

出力の言語は次の順で決まる。ソースによると、画面で選んだ値（`settings` テーブルの `output_language`）が最優先で、次に環境変数 `ARTEX_LANG`、`config.json` の `language`、既定の値の順になる。言語の指示はエージェントのプロンプトに差し込まれる。エージェントの推論の中身（中国語のプロンプト）は、言語を変えても変わらない。変わるのは、人が読む側の文である。通知の重大度と状態の表示や、サーバーが返す重大度と状態の名前も、同じ言語に従う。

## Session input box send key

Chat の画面と、タスクの詳細にあるメインのエージェントの入力欄は、送信のキーを共有している。「Enter to send, Shift+Enter for newline」（Enter で送信、Shift+Enter で改行）か、「Ctrl+Enter to send, Enter for newline」（Ctrl+Enter で送信、Enter で改行）から選ぶ。保存を押す必要はなく、このブラウザだけに保存される。アカウントには同期されない。

## 知っておくこと

- カードの文章の多くは、エージェントの動きに触れている。動いているタスクの途中で、通信の記録、グローバルプロキシ、Web 検索を切り替えると、エージェントが作り直されて、それ以降の呼び出しの前提が変わる。
- 値の検証は場所によって違う。グローバルプロキシ、ワーカーの数、出力の言語は、保存のときに断られる。検索のプロキシ、Python のパス、検索の元は、そのまま受け入れられる。
- エラーの文は、中国語、韓国語、英語が混ざる。
