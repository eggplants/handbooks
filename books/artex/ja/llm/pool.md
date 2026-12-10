# プール、リトライ、レート制限

有効なプロファイルが 402 を返し続けると、タスクは `running` のまま、先へ進まなくなる。有効なプロファイルを別のものに切り替えると、ほかに何もしなくても、続きが動き出す。ローテーションはこの切り替えを、人の代わりに ARTEX にさせる仕組みである。

## 既定では、切り替えない

ローテーションは既定でオフである。オフのあいだは有効なプロファイルしか使われず、失敗はそのまま失敗になる（タスクごとの LLM の列は別の仕組みで、ローテーションがオフでも働く。後述）。五つのリトライの層（後述）を使い切っても答えが来なければ、タスクは先へ進まない。

## ローテーションをオンにする

[「LLM」](README.md)のページの右上の「Rotation settings」を開き、「Enable rotation」をオンにする。API では `PUT /api/settings` に `{"llm_pool_enabled":true}` を渡す。

![LLM rotation · failover のシート。Enable rotation がオンで、その下に、固定されたモデルが失敗しても切り替える設定と、Rotation order の一覧が並ぶ](../images/screen-llm-rotation.png)

ローテーションの切り替え先は API キーを入れたほかのプロファイルである。キーのあるプロファイルが二つ以上ないと、切り替わらない（ソースの読みによる）。オンにすると、モデルを指定していないエージェントは、いまのプロファイルが使えなくなったとき（残高の不足、キーの期限切れ、レート制限、サービスのエラー）に、次のプロファイルへ自動で切り替わる。順番は次のとおりである。

- 有効なプロファイルがいつも先頭になる。
- 残りは、プロファイルの「Rotation priority」が大きい順に続く。同じ値のものは交代で先頭に来る。
- 「Exclude from rotation」をオンにしたプロファイルは、切り替え先にならない。
- コンテキストウィンドウに、いまの要求が収まらないプロファイルは、飛ばされる。
- エージェントにプロファイルを結びつけているときと、チャットでプロファイルを選んだときは、ローテーションに加わらない。

指定したプロファイルが失敗したときも切り替えたいなら、「Fall back even when a pinned model fails」をオンにする（`llm_pool_bind_fallback`）。オンにすると、エージェントに結びつけたプロファイルと、チャットで選んだプロファイルが、失敗したときにローテーションへ戻る。既定では、それらのプロファイルだけが使われ、失敗はそのまま失敗になる。タスクに指定したプロファイルには、この設定は効かない。タスクの列（Task LLM configuration chain）は別の仕組みで、残高や割り当ての枯渇（402 など。429、401、403、5xx は含まない）で失敗すると、ローテーションの設定にかかわらず、列の次のプロファイルへ進む（画面では「Backup」と出る。ソースの読みによる）。

## 切り替わる様子

有効なプロファイルを、常に 402 を返す stub-broken にしてから、タスクを走らせた。ローテーションの順番は stub-broken、stub-primary の順である。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/llm/pool \
    | jq -c '{enabled,bind_fallback,chain:[.chain[]|{name,active,state,fails,trips,cooldown_secs}]}'
{"enabled":true,"bind_fallback":false,"chain":[{"name":"stub-broken","active":true,"state":"tripped","fails":0,"trips":1,"cooldown_secs":35},{"name":"stub-primary","active":false,"state":"ok","fails":0,"trips":0,"cooldown_secs":0}]}
```

stub-broken は `tripped`（切り離し）になり、残りの待ち時間が 35 秒だった。タスクは stub-primary で続けて、`done` で終わった。ARTEX のログには、この切り替えが残る。

```console
$ docker logs artex 2>&1 | grep -a llmpool | tail -4
2026/12/09 22:34:15 [llmpool] LLM 轮询已启用，链路(2): [stub-primary/stub-model stub-broken/stub-model]
2026/12/09 22:34:15 [llmpool] LLM 轮询已启用，链路(2): [stub-broken/stub-model stub-primary/stub-model]
2026/12/09 22:34:15 [llmpool] 配置 "stub-broken"(stub-model) 已熔断：openai: status 402: {"error": {"message": "stub: forced failure 402", "type": "stub_error"}}
2026/12/09 22:34:15 [llmpool] LLM 故障转移："stub-broken"(stub-model) → "stub-primary"(stub-model)，原因：openai: status 402: {"error": {"message": "stub: forced failure 402", "type": "stub_error"}}
```

ログは中国語である。上の二行はローテーションを有効にしたことと、有効なプロファイルを切り替えたことで、順番が組み直されたという記録で、先頭が `stub-broken` に変わっている。三行目は、「設定 stub-broken が切り離された」で、四行目は、「stub-broken から stub-primary へ、フェイルオーバーした。理由は次のとおり」である。

## 切り離しの規則

プロファイルは、失敗が続くと、一時的に切り離される。待ち時間のあいだ、ローテーションはそのプロファイルを飛ばす。

- 一過性の失敗（429、5xx、ネットワークのエラー）は、連続で数えて、しきい値（既定は 3 回）に達したときに切り離す。そのあいだ、カードには「Degraded · N failures」と出る。
- 確定的な失敗はしきい値を待たずに、すぐ切り離す。残高の不足（402）、キーの期限切れ（401、403）、モデルがない（404）である。
- 一度でも成功すると、失敗の数は 0 に戻る。たまに調子が悪くなるだけのプロファイルは、少しずつ積み上がって、切り離されることがない。
- 待ち時間は切り離しのたびに、1 分、5 分、30 分と延びる。
- 状態はデータベースに入る。ARTEX を再起動しても、残る。

待ち時間が終わる前に戻したいときは、「Rotation settings」の「Rotation order」を使う。切り離されたプロファイルがあれば、「Recover all」のボタンと、プロファイルごとの更新のアイコン（「Recover now」）が出る。どちらもブレーカーを解いて、次の呼び出しで、そのプロファイルを試す。API では `POST /api/llm/pool/reset` に、`{"id":2}`（そのプロファイルだけ）か、`{}`（すべて）を渡す。応答は `GET /api/llm/pool` と同じ、プールの状態である。本文を省くと、`{"error":"EOF"}` が返る。

## 五つのリトライの層

一回の呼び出しの失敗は内側から外側へ、五つの層を順に通る。外の層の番は、内側の層が尽きてから来るので、回数は掛け算になる。全部を最大にすると、一度のつまずきが、数十回の要求になる。

![Retry & backoff のタブ。五つの層のカードが並び、それぞれに、働く条件と、回数と、間隔の欄がある](../images/screen-llm-retry.png)

| 層 | 働くとき | 既定の回数 | 間隔 |
|---|---|---|---|
| Connection retry | 200 を受け取る前の失敗。接続のリセット、読み書きのタイムアウト、DNS の失敗、HTTP 408、429、500、502、503、504 | 3 | 0.5 秒、1 秒、2 秒の指数（上限 8 秒） |
| Empty-response retry | OpenAI 形式のみ。HTTP 200 で `finish_reason` が正常なのに、本文が全部空のとき（ゲートウェイの空のフレームなど）。`max_tokens` で切れた空は除く | 2 | 0.5 秒、1 秒、2 秒の指数（上限 8 秒） |
| Same-provider safe-window retry | ストリームが始まったあと（200 を受け取ったあと）、呼び出し側へトークンが一つも渡る前に、切れたとき | 2 | 0.5 秒、1 秒の指数（上限 4 秒） |
| Rotation circuit breaker | 一過性の失敗が、連続でしきい値に達したとき。確定的な失敗は、すぐ | 連続 3 回 | 1 分、5 分、30 分 |
| Intent re-run | 内側の層が尽きたか、出力を渡し始めたあとにストリームが切れて、ワーカーが `model_error` で終わったとき。意図の全体を、最初からやり直す | 2 | 3 秒で固定 |

層ごとに、働かない場合もある。

- Connection retry は 400、401、403、404、413、422 などを、確定した拒否として、やり直さない。
- Safe-window retry は、割り当ての枯渇（402、`insufficient_quota`）、コンテキストの超過（413、context length）、確定した拒否を、やり直さない。
- Intent re-run は、タスクの LLM の列がすでに扱った割り当ての枯渇を、やり直さない。有効なプロファイルが返した 402 は、やり直す（3 秒おきに二回。ソースによる）。タスクが一時停止、停止、まとめの段階に入ったときは、待たずに譲る。

回数と間隔は、「Retry & backoff」のタブで変える。空欄は既定で、`-1` は、その層を使わない（ブレーカーなら、一過性の失敗では切り離さない）。「Reset all to defaults」で、すべて既定に戻る。保存はすぐに効く。ただ、いま進んでいる呼び出しは、前の値のままである。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/llm/retry-policy
{"connect":{"attempts":0,"interval_ms":0},"empty":{"attempts":0,"interval_ms":0},"stream":{"attempts":0,"interval_ms":0},"breaker":{"attempts":0,"interval_ms":0},"intent":{"attempts":0,"interval_ms":0}}
```

すべて 0 なのは、既定を使っているという意味である。`POST /api/llm/retry-policy` で、同じ形の本文を送って変える。

## レート制限

プロファイルの「Rate limit per second」と「Rate limit per minute」は、そのプロファイルを使うすべてのエージェントで、呼び出しの回数を分け合う。0 は無制限である。複数のワーカーが同じキーを使うので、提供元のレート制限に近い値を入れておくと、429 の連続を避けられる。本書の検証環境は、スタブを相手にしていたので、この制限が実際にどう効くかは、動かして確かめていない。

## 知っておくこと

- ローテーションが切り替えるのは、モデルを指定していない呼び出しだけである。エージェントに結びつけたプロファイルと、チャットで選んだプロファイルは、「Fall back even when a pinned model fails」をオンにしない限り、失敗がそのまま失敗になる。タスクの列は別で、割り当ての枯渇のときは、列の次のプロファイルへ進む。
- 切り替わると、提供元が変わる。タスクの列を進むときも同じである。標的の情報を送ってよい相手だけを、ローテーションにもタスクの列にも入れる。ローテーションに入れたくないプロファイルは、「Exclude from rotation」でも外せる。
- 切り離しとフェイルオーバーのログは、中国語である。ログの読み方は [「Logs: サーバーのログを読む」](../system/logs.md)にある。
