# OpenAI 互換のローカルモデルにつなぐ

ARTEX の判断はすべて LLM の API を通る。標的の応答も、見つけた資産の情報も、ツールの出力として、モデルの提供元に渡る。外へ出せない情報を扱うなら、モデルも手元に置くことになる。手元のモデルをつなぐ口は、OpenAI 互換の Chat Completions である。

ここに、書き手の側の断りがある。本書では実在のローカルモデルのサーバー（Ollama、vLLM、llama.cpp のサーバーなど）を動かしていない。つなぎ方の検証には OpenAI 互換のスタブ（[「モデルなしで画面と流れを確かめる」](stub-llm.md)）を使った。ARTEX の側の動きは実機で確かめた。URL の組み立て、鍵の扱い、接続の試験の時間切れ、要求の大きさである。モデルのサーバーの側の設定はそのソフトの文書に従う。

## ARTEX が相手に求めるもの

ARTEX は Base URL の末尾に `/chat/completions` を足して、`POST` する。モデルの一覧を取るときは、`/models` を足して、`GET` する。ARTEX は `/v1` を補わない。スタブが受けたパスを並べると、次のとおりだった。

| 「Base URL」に入れた値 | 相手が受けたパス |
|---|---|
| `http://llm:9000/v1` | `/v1/chat/completions` |
| `http://llm:9000/api` | `/api/chat/completions` |
| `http://llm:9000` | `/chat/completions` |

`/v1` 以下で答えるサーバーには「Base URL」に `/v1` まで入れる。入れ忘れると、`/chat/completions` が 404 になる。

もう一つ、モデルが関数の呼び出し（tool calling）に対応していることが要る。ARTEX の要求はツールの定義を `tools` に入れて送り、モデルが `tool_calls` で呼び出しを返す。目標の登録も、計画も、事実の記録も、エージェントはツールの呼び出しで行う。対応していないモデルでは、この仕組みが働かない。

## 要求の大きさ

要求は思ったより大きい。スタブの記録（`requests.jsonl`）から、一つのタスクが最初に送った要求の大きさを、役割ごとに測った。標的の一つのページを一度読むだけの、いちばん小さなタスクである。文字数はトークンの数ではない。

| 役割 | メッセージの文字数 | ツールの数 | ツールの定義の文字数 |
|---|---|---|---|
| 目標を分ける（goals） | 約 2,800 | 3 | 約 2,300 |
| 計画する（planner） | 約 7,300 | 40 | 約 27,300 |
| 調べる（worker） | 約 3,700 | 27 | 約 21,700 |
| 報告書を書く（reporter） | 約 4,400 | 23 | 約 15,900 |

計画の最初の要求はメッセージとツールの定義を合わせて 3 万 5 千文字ほどある。システムプロンプトだけで 5,400 文字で、そのうち 2,952 文字が中国語の漢字だった。トークンの数え方はモデルで違う。それでも、数千トークンの窓には最初の一回も入らない。1 万トークンを大きく超えると見込んで、余裕のあるモデルを選ぶ。会話が進むと、メッセージは、さらに増える。

プロファイルの「Context window (K)」には、モデルの実際の窓を入れる。0 のままだと 200K として扱われて、窓の小さなモデルでは、会話の圧縮が始まる前に、サーバーが要求を断る（欄の説明は、[「LLM プロファイル: モデルごとの接続」](../llm/profiles.md)にある）。

## 同じネットワークにモデルを置く

閉じた検証環境（[「`docker network create --internal` で閉じた検証環境を作る」](isolated-lab.md)）では、ARTEX は外のモデルの API に届かない。モデルのサーバーも同じ内部ネットワークのコンテナにして、コンテナの名前で呼ぶ。本書の環境では、スタブが `llm` という名前でその役を務めている。

```console
$ docker run -d --name artex --network artex-lab \
    -e ARTEX_LLM_PROVIDER=openai \
    -e ARTEX_LLM_BASE_URL=http://llm:9000/v1 \
    -e ARTEX_LLM_MODEL=stub-model \
    -e OPENAI_API_KEY=sk-stub-not-a-real-key \
    ...
```

実在のモデルに替えるときは、`llm` を、そのモデルのサーバーのコンテナに替える。名前と、ポートと、`ARTEX_LLM_MODEL` を、サーバーの文書にあるものに合わせる。モデルの重みの取得には、外への通信が要る。重みは閉じたネットワークの外で取得しておき、ボリュームか、イメージに入れて、閉じたネットワークのコンテナに渡す。この手順は本書では動かしていない。

ホストや別のマシンで動くモデルにつなぐと、閉じたネットワークから外へ出る経路が、一本できる。その経路を何が通るかは、中継の設定で決まる。閉じた環境の前提が変わるので、本書では扱わない。

## 登録するときの注意

環境変数でも、画面の「New model profile」でも、入れる値は同じである。「Format」は `OpenAI (Chat Completions)` を選ぶ。

**「API Key」を空にしない。** 鍵を確かめないサーバーでも、任意の文字列を入れる。鍵が空のプロファイルは、保存も、有効にすることもできるが、タスクには割り当てられない。

```console
$ jq -n '{description:"x", goal:"y", llm_profile_ids:[1]}' \
    | api -X POST $BASE/api/tasks -d @-
{"error":"LLM configuration #1 not found, or its API Key is not set"}
```

`api` は、[「`curl` と `jq` で API からタスクを作る」](api-task.md)で作った関数である。`local` のような文字列を入れた別のプロファイルは、同じ操作で、タスクを作れた。

接続の試験（「Test connection」）は、30 秒で打ち切られる。40 秒かけて答えるサーバーに試験を向けると、30 秒後に、次の応答が返った（`time` は bash のもの）。

```console
$ TIMEFORMAT='%R s'
$ time jq -n '{provider:"openai", model:"m", base_url:"http://slow:9100/v1",
    api_key:"local", streaming:false}' | api -X POST $BASE/api/llm/test -d @-
{"error":"context deadline exceeded","ok":false}
30.008 s
```

遅いサーバーはスタブの `do_POST` の先頭に `time.sleep(40)` を足して作った。

最初の要求でモデルを読み込むサーバーでは、一度目の試験がこれで失敗することがある。サーバーが読み込みを終えてから、試し直す。エージェントの実際の呼び出しに、ARTEX の側の時間切れがあるかは、本書では確かめていない。HTTP クライアントには全体の時間切れを設けていないことを、ソースで確かめただけである。

つながらないときの応答は、スタブで再現した。

| 状況 | `error` の中身 |
|---|---|
| 名前が引けない | `Post "http://ollama:11434/v1/chat/completions": dial tcp: lookup ollama on 127.0.0.11:53: server misbehaving` |
| 名前は引けるが、ポートが閉じている | `Post "http://acme-shop:11434/v1/chat/completions": dial tcp 172.20.0.3:11434: connect: connection refused` |
| 答えが 30 秒以内に返らない | `context deadline exceeded` |

名前が引けない場合は、モデルのコンテナが ARTEX と同じネットワークにいないか、名前が違っている。`docker network inspect artex-lab` で、つながっているコンテナを確かめる。

## 同時の要求を絞る

ARTEX は、計画する役と、調べる役（既定では 3 つ並列）と、報告書を書く役が、同時にモデルを呼ぶ。起動のログの `workers=3` が調べる役の数である。手元のサーバーが同時の要求をさばけないなら、二つのやり方がある。

- ワーカーの数を減らす。「System settings」の `workers` で、次に始まるタスクから効く。
- プロファイルの「Rate limit per second」と「Rate limit per minute」で、呼び出しの回数を絞る。同じプロファイルを使うすべてのエージェントで共有する。

どちらも、効き目は本書では測っていない。

## 知っておくこと

- ARTEX は「Base URL」の末尾に `/chat/completions` を足す。`/v1` は補わない。
- 相手には、関数の呼び出し（tool calling）への対応が要る。
- 最初の要求だけで、メッセージとツールの定義が、合わせて 3 万 5 千文字ほどある。窓の小さなモデルは使えない。
- 「Context window (K)」に、モデルの実際の窓を入れる。
- 「API Key」は、鍵が要らないサーバーでも、空にしない。
- 接続の試験は 30 秒で打ち切られる。
- 本書は実在のローカルモデルのサーバーを動かしていない。
