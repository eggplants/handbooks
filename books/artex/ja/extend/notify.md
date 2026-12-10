# Notifications: 結果を外へ知らせる

所見が一つ登録されると、数秒のうちに、決めておいた宛先へ HTTP の要求が飛ぶ。受け手として標準ライブラリだけの Python を立て、ARTEX の通知の宛先に指定したところ、次の二つの要求が受け手のログに残った。一つ目はテスト送信、二つ目は、ワーカーが登録した所見の通知である。

```console
$ docker logs hook
POST /notify content-type=application/json; charset=utf-8 ua=Go-http-client/1.1 x-lab-token=lab-secret-123
{"title":"[🔵 Low] 테스트 메시지 · 채널 설정 정상","batch":false,"count":1,"items":[{"finding_id":0,"name":"테스트 메시지 · 채널 설정 정상","vulnclass":"연결 테스트","severity":"low","summary":"ARTEX 알림 채널 테스트 메시지입니다. 이 메시지를 받으셨다면 채널 설정이 정상입니다.","assets":["artex.example.com"],"detail_url":"https://artex.example.com"}]}
POST /notify content-type=application/json; charset=utf-8 ua=Go-http-client/1.1 x-lab-token=lab-secret-123
{"title":"[🔵 Low] Server header discloses the implementation and its version","batch":false,"count":1,"items":[{"finding_id":35,"name":"Server header discloses the implementation and its version","vulnclass":"Information disclosure","severity":"low","summary":"The response to GET / carries 'Server: BaseHTTP/0.6 Python/3.12.16'. The header names the HTTP server library and the Python version.","assets":[],"detail_url":"https://artex.example.com/function/findings/detail?id=35"}]}
```

テスト送信の文は韓国語で固定されている。所見の文は、モデルが書いたものである。

## 通知が届くまで

ワーカーが `report_finding` で所見を登録すると、ARTEX は、絞り込みの条件に合う有効なチャンネルのそれぞれについて、配信の記録を一行ずつ作る。配信を受け持つ部分が三秒ごとに、送る順番が来た記録を拾って送る。所見が保存されてから、メッセージが宛先に着くまでの遅れは、この三秒が主な原因である。リアルタイムのチャンネルは拾ったその場で送る。まとめ送りのチャンネルは、間隔が過ぎるのを待つ（後述）。

サイドバーの「Notifications」を開くと、上に五つの数が並ぶ。

![Notifications のページ。右上に Master switch、その下に Channels、Sent today、Pending、Failed、Longest backlog の五つの数があり、Global settings、チャンネルのカード二枚が続く](../images/screen-notify.png)

| 数 | 意味 |
|---|---|
| Channels | 有効なチャンネルと、全体の数 |
| Sent today | 今日、送り終えた数 |
| Pending | 待っている数 |
| Failed | 失敗のまま残っている数 |
| Longest backlog | いちばん長く待っている配信の待ち時間。長く伸びたままのとき、「Delivery may be stalled」の注意が出る |

右上の「Master switch」は、すべてのチャンネルを止めるスイッチである。ソースのコメントによると、既定でオンで、メンテナンスのあいだ、一操作で送信を止めるために置かれている。API では `PUT /api/settings` の `notify_enabled` を変える。オフにすると、`GET /api/notify/meta` の `enabled` が `false` になる。

## チャンネルを足す

「Add channel」を押すと、「Add notification channel」のシートが開く。送り先の種類は六つある。

| 種類 | 入れるもの | 既定のレート制限 |
|---|---|---|
| DingTalk | Webhook URL、署名の秘密（ボットが「署名」を使うときだけ） | 毎分 20 |
| Feishu | Webhook URL、署名検証の秘密（ボットで署名検証を有効にしたときだけ） | 毎分 100 |
| WeCom | Webhook URL | 毎分 20 |
| Generic Webhook | 宛先の URL、要求のメソッド、ヘッダー、本文のひな形 | 無制限 |
| Telegram | Bot Token、Chat ID、API の URL（自前の Bot API のリバースプロキシを使うときだけ） | 毎分 20 |
| Email | SMTP サーバー、ポート、アカウント、パスワード、送信者、宛先、暗黙の TLS | 毎分 60 |

メールのポートは 587 なら STARTTLS を使い、465 なら「Implicit TLS」をオンにする。宛先はコンマで区切って複数を書ける。

![Add notification channel のシート。DingTalk を選んだところで、Channel type、Channel name、Webhook URL、Signing secret、Delivery timing、Rate limit、Filter rules が縦に並ぶ](../images/screen-notify-add.png)

どの種類にも共通する欄は、次のとおりである。

| 欄 | 内容 |
|---|---|
| Channel name | 一覧に出る名前 |
| Delivery timing | 「Real-time」（所見ごとに一通）か、「Digest」（間隔ごとに一通にまとめる） |
| Rate limit (per minute) | 一分あたりの上限。空なら種類の既定、0 なら無制限。超えた分は、捨てずに遅らせる |
| Enable this channel | オフにすると、このチャンネルには送らない |
| Filter rules | どの所見を送るか（後述） |

保存したチャンネルを開いたシートの「Send test message」を押すと、保存してある設定で、テストの一通が送られる（シートで直した内容は、保存するまで試されない）。API では `POST /api/notify/channels/{id}/test` である。保存したあとは、画面では種類を変えられない。種類の変更はすべての認証情報を入れ替えるのと同じなので、新しいチャンネルを作り直す（API の `PATCH` は `kind` を受け付ける。ソースによる）。

本書の検証で動かしたのは、Generic Webhook だけである。DingTalk、Feishu、WeCom、Telegram、Email は、宛先のサービスが外にあるので、実行していない。

## Webhook を試す

受け手は要求の行と本文を、そのまま出力するだけの Python で足りる。

```python
import http.server, json, sys
class H(http.server.BaseHTTPRequestHandler):
    def do_ANY(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n).decode("utf-8", "replace") if n else ""
        print(f"{self.command} {self.path} content-type={self.headers.get('Content-Type')} ua={self.headers.get("User-Agent")} x-lab-token={self.headers.get("X-Lab-Token")}", flush=True)
        print(body, flush=True)
        self.send_response(200); self.send_header("Content-Length", "2"); self.end_headers(); self.wfile.write(b"ok")
    do_POST = do_PUT = do_PATCH = do_GET = do_ANY
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(("0.0.0.0", 9100), H).serve_forever()
```

f 文字列の中の二重引用符は Python 3.12 以降でないと書けない。本書で作った ARTEX のイメージには 3.12 が入っているので、そのまま使い回せる。`hook.py` として保存し、ARTEX と同じネットワークで動かす。

```console
$ docker run -d --name hook --network artex-net --entrypoint python3 \
    -v "$PWD/hook.py:/hook.py:ro" artex:0.3.15-global.1 /hook.py
```

チャンネルは API でも作れる。`config` に、宛先の `url`、`method`、`headers` を入れる。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/notify/channels \
    -d '{"name":"lab-hook","kind":"webhook","enabled":true,"mode":"realtime","config":{"url":"http://hook:9100/notify","method":"POST","headers":{"X-Lab-Token":"lab-secret-123"}}}'
{"id":4}
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/notify/channels/4/test -d '{}'
{"latency_ms":0,"ok":true}
```

一覧で読み返すと、`url` と `headers` は、値が伏せられている。宛先の URL にトークンが入っていることも、ヘッダーに認証の情報が入っていることも多いからである。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/notify/channels \
    | jq -c '.channels[0] | {id,name,config,rate_per_min}'
{"id":4,"name":"lab-hook","config":{"headers":"__masked__","method":"POST","url":"__masked__:…notify"},"rate_per_min":0}
```

### `headers` は、オブジェクトで渡す

画面の「Custom request headers」は、一行に一つ、`KEY=VALUE` で書く。API の `headers` に同じ形の文字列を渡すと、保存はされるのに、ヘッダーは付かない。検証では、`"headers":"X-Lab-Token=lab-secret-123"` と書いたチャンネルが `{"id":3}` で作られ、一覧には `"headers":"__masked__:…et-123"` と出たが、受け手の `x-lab-token` は `None` だった。ARTEX が読むのは、キーと値がどちらも文字列のオブジェクトだけで、文字列は、エラーにならずに捨てられる。画面は書かれた行を、オブジェクトに直してから送っている。

### 本文のひな形

宛先の形式が決まっているサービスには、「Request body template」で本文を組み替える。ひな形は Go のテンプレートである。

```text
{{.Title}} {{.Batch}} {{.Count}} {{.HomeURL}} {{.SentAt}}
```

これらはメッセージ全体の変数である。`{{range .Items}}` の中では `.Name`、`.VulnClass`、`.Severity`、`.Summary`、`.Assets`、`.DetailURL`、`.StatusLabel` が使える。文字列を差し込むときは、`{{.Title}}` ではなく `{{json .Title}}` と書く。前者はタイトルの中の引用符で、JSON が壊れる。空なら、冒頭に見た、組み込みの本文が使われる。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/notify/channels \
    -d '{"name":"lab-hook-tpl","kind":"webhook","enabled":true,"mode":"realtime","config":{"url":"http://hook:9100/tpl","method":"PUT","body_template":"{\"text\":{{json .Title}},\"count\":{{.Count}}}"}}'
{"id":7}
```

所見の通知は次の要求として、受け手のログに残った。メソッドは指定した `PUT` になった。

```text
PUT /tpl content-type=application/json; charset=utf-8 ua=Go-http-client/1.1 x-lab-token=None
{"text":"[🔵 Low] Server header discloses the implementation and its version","count":1}
```

## 絞り込む

「Filter rules」で、チャンネルごとに、送る所見を絞る。何も書かなければ、すべての所見を送る。

| 欄 | 内容 |
|---|---|
| Minimum severity | 「No limit」「Low and above」「Medium and above」「High and above」「Critical only」。API の `min_severity` には、`low`、`medium`、`high`、`critical` を入れる |
| Send only these vulnerability types | 一行に一つのキーワード。脆弱性の種類に、大文字と小文字を区別せずに部分一致したものだけを送る。空なら全部 |
| Exclude these vulnerability types | 同じ形で、一致したものを除く。除外が、含めるより優先する |
| Limit by task ID、Limit by asset ID | 空なら無制限。入れると、その所見のタスクや資産と、一つでも重なるものだけを送る |
| Also send when a vulnerability's handling status changes | 所見の対応の状態が変わったときにも送る。リアルタイムのチャンネルだけで意味を持つ |

API では `filter` に、`min_severity`、`task_ids`、`asset_ids`、`vulnclass_include`、`vulnclass_exclude`、`on_status_change` を入れる。

「重大なものは、すぐに。それ以外は、まとめて」と使い分けたいときは、チャンネルを二つ作る。一つはリアルタイムで、最低の重大度を `high` にする。もう一つはまとめ送りで、重大度を絞らない。

最低の重大度を `high` にしたチャンネルに、ほかのチャンネルと並べて、低（Low）の所見を二件流した。配信の記録には、そのチャンネルの行が一つもなかった。値の打ち間違いは保存のときに断られる。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/notify/channels \
    -d '{"name":"typo","kind":"webhook","config":{"url":"http://acme-shop:8080/x","method":"POST"},"filter":{"min_severity":"hgih"}}'
{"error":"올바르지 않은 최소 심각도입니다: \"hgih\". low / medium / high / critical 중에서 선택하거나, 비워 두면 제한하지 않습니다"}
```

ソースのコメントによると、読み込みのときに絞り込みの JSON が壊れていれば、絞り込みなしとして扱われる。送り漏らすより、多く送るほうを選んだ設計である。

## まとめて送る

「Digest」にしたチャンネルは、所見ごとには送らず、一定の間隔でためた分を一通にして送る。間隔は「Global settings」の「Digest interval (minutes)」で、全部のまとめ送りのチャンネルに共通である。既定は 30 分で、1 分から 1440 分（一日）まで指定できる。範囲の外は保存のときに断られる。

```console
$ curl -s -X PUT -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/settings -d '{"notify_digest_interval_min":0}'
{"error":"The summary interval must be between 1 and 1440 minutes"}
```

間隔を 1 分にして、まとめ送りのチャンネルと、リアルタイムのチャンネルを並べ、所見が二件出る場面を作った。次がそのときの配信の記録である。同じ所見への配信がチャンネルによって、いつ送られたかを見る。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/notify/deliveries?page_size=20' \
    | jq -r '.deliveries[] | [.id,.finding_id,.channel_name,.state,.attempts,.created_at[11:19],(.sent_at // "-")[11:19]] | @tsv'
9	32	lab-hook-tpl	sent	1	22:53:42	22:53:42
8	32	lab-hook-digest	sent	1	22:53:42	22:54:42
7	32	lab-hook	sent	1	22:53:42	22:53:42
6	31	lab-hook-tpl	sent	1	22:53:42	22:53:42
5	31	lab-hook-digest	sent	1	22:53:42	22:54:42
4	31	lab-hook	sent	1	22:53:42	22:53:42
```

列は配信の番号、所見の番号、チャンネル、状態、試行の回数、作った時刻、送った時刻の順である。時刻は UTC である。リアルタイムの二つは、作った時刻と同じ秒に送り終えている。`lab-hook-digest` の二行は一分後に送られた。受け手には、二件が一通にまとまって届いた。タイトルは「취약점 요약 · 총 2건」（脆弱性の要約・計 2 件）で、`batch` が `true`、`count` が 2、`items` に所見が二件並んでいた。

まとめ送りが出るのは、そのチャンネルで待っている配信のうち、最も古いものの年齢が間隔に届いたときである。ソースによると、時計の区切りに合わせる方式ではないので、作ったばかりのチャンネルが、一件だけの「まとめ」を直ちに出すことも、たまった分が、さらに次の周期まで待たされることもない。

## 配信の記録と再送

「Delivery log」のタブには、配信の一行ごとに、時刻、所見、チャンネル、状態、試行の回数、エラーが並ぶ。チャンネルと状態で絞れる。

![Delivery log のタブ。二行の配信が並び、どちらも Low の所見で、チャンネルは lab-hook、状態は Delivered、試行は 1 になっている](../images/screen-notify-log.png)

状態は API では五つある。

| 状態 | 意味 |
|---|---|
| `pending` | 送るのを待っている |
| `sending` | 配信の担当が引き取り、送っている途中 |
| `sent` | 送り終えた |
| `failed` | 再試行を使い切った。または、再試行しても直らない失敗（408 と 429 以外の HTTP の 4xx の応答など）で、一回目で止まった。手で再送できる |
| `skipped` | チャンネルが無効になっていて、送らなかった |

配信が一時的な失敗に終わったときは、自動で再試行する。待ち時間の表は、1 秒、5 秒、30 秒だが、試行の回数を先に数えるので、実際の待ちは、5 秒と 30 秒の二回である（ソースによる）。試行は最初の一回を含めて三回までである。受け手のコンテナを止めてから所見を一つ出すと、`attempts` が 3 になって、配信は `failed` で止まった。

```console
$ docker stop hook
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/notify/deliveries?state=failed' \
    | jq -c '{total, d:(.deliveries[0] | {id,finding_id,channel_name,state,attempts,last_error})}'
{"total":1,"d":{"id":10,"finding_id":"33","channel_name":"lab-hook","state":"failed","attempts":3,"last_error":"Still failed after 3 retries: 요청에 실패했습니다: Post hook:9100: dial tcp: lookup hook on 127.0.0.11:53: server misbehaving"}}
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/notify/meta | jq -c .stats
{"channels":1,"channels_on":1,"pending":0,"failed":1,"sent_today":2,"backlog_age_ms":0}
```

`last_error` の前半は英語で、後半は韓国語の「要求に失敗した」である。宛先は、URL のパスが出ず、`hook:9100` だけである。受け手を戻して、画面の「Resend」か、`POST /api/notify/deliveries/{id}/retry` を呼ぶと、配信が送り直される。

```console
$ docker start hook
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/notify/deliveries/10/retry -d '{}'
{"ok":true}
```

数秒後に配信を読み直すと、状態は `sent`、試行の回数は 1 に戻っていた。

## 詳細へのリンク

通知の本文の `detail_url` は「Global settings」の「Link base URL」を基準に作られる。基準が空なら、`detail_url` も空で、「View details」のボタンは付かない。基準を入れると、所見の詳細の画面を指す URL になる。冒頭の二つ目の要求の `https://artex.example.com/function/findings/detail?id=35` がその例で、基準の末尾のスラッシュは保存のときに取り除かれる。

```console
$ curl -s -X PUT -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/settings -d '{"notify_public_base_url":"ftp://x"}'
{"error":"The link base address must start with http:// or https://"}
```

設定のキーは `notify_public_base_url` で、画面の外から見える ARTEX のアドレスを入れる。

## 宛先の制限

通知の宛先は ARTEX のサーバーから出る要求である。内側のサービスを狙った要求に使われないように、ループバックとリンクローカルのアドレスには送らない。プライベートネットワークのアドレス（RFC 1918）には送れる。社内に立てたサービスへ送る使い方があるので、ソースのコメントによると、わざと許している。この制限は内側のサービスへの要求をすべて防ぐものではない。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/notify/channels \
    -d '{"name":"meta","kind":"webhook","config":{"url":"http://169.254.169.254/x","method":"POST"}}'
{"error":"대상 URL이 올바르지 않습니다: 로컬 또는 링크 로컬 주소 169.254.169.254 로는 전송하지 않습니다 (로컬 서비스로 보내야 하면 ARTEX_NOTIFY_ALLOW_LOCAL=1 로 설정하세요)"}
```

エラーは「宛先の URL が正しくない。ローカルかリンクローカルのアドレス 169.254.169.254 には送らない（ローカルのサービスへ送る必要があれば、`ARTEX_NOTIFY_ALLOW_LOCAL=1` を設定する）」という意味である。`127.0.0.1` も、同じ文で断られた。エラー文はこの環境変数を設定すれば許すと案内している。本書では設定を試していない。Docker のネットワークの中のコンテナ名（`hook`）は、プライベートアドレスに解決されるので、そのまま通った。

そのほかの入力の誤りも保存のときに断られる。名前が空、種類が六つの外、配信の方式が `realtime` と `digest` の外、宛先の URL が空、のどれも、韓国語のエラーが返った。「Link base URL」と「Digest interval」の誤りは、英語のエラーだった。

## 知っておくこと

- メッセージの枠（テスト送信の文、まとめ送りの題、チャンネルの保存のときのエラー）は、韓国語である。失敗の理由は、英語と韓国語が混じる。所見の名前と要約は、モデルが書いた文が、そのまま入る。
- 所見の要約と資産の名前が、宛先のサービスに渡る。外に出してよい内容かを、チャンネルを足す前に確かめる。
- 一覧の応答で伏せられるのは、種類ごとに決まった欄（Webhook の `url` と `headers`、DingTalk と Feishu の `webhook` と `secret`、WeCom の `webhook`、Telegram の `bot_token`、メールの `password`）である。画面の伏せられた欄には「新しい値を入れると上書き、空にするとこの欄を削除」と出る。
- DingTalk、Feishu、WeCom、Telegram、メールの送信は、実行していない。
