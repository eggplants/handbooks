# ARI を有効にして試す

ARI は Asterisk の内蔵の HTTP サーバーの上で動く。HTTP サーバーを有効にして、ARI のユーザーを作る。

## HTTP サーバーと ARI を有効にする

```ini
; /etc/asterisk/http.conf
[general]
enabled=yes
bindaddr=127.0.0.1
bindport=8088
```

```ini
; /etc/asterisk/ari.conf
[general]
enabled=yes
pretty=yes

[alice-app]
type=user
read_only=no
password=ari-secret-1
password_format=plain
```

`http.conf` の `bindaddr` は、サンプルの既定が `127.0.0.1` で、同じマシンからしか接続できない。外から使うときは、TLS（`tlsenable`）と、必要なアドレスだけを許す制限を、先に用意する。

`ari.conf` の `[general]` の `pretty=yes` は応答の JSON を、読みやすく整形する（本書の例のため。本番では `no` のままにする）。`[alice-app]` は、ARI のユーザーで、`type=user` が要る。`read_only=no` は、命令を送る（状態を変える）操作を許す。`yes` にすると、参照だけを許す。`password_format` は、`plain`（既定）か `crypt` で、`crypt` なら、`password` に、暗号化した文字列を書く。

```console
$ asterisk -rx 'ari mkpasswd ari-secret-1'
; Copy the following two lines into ari.conf
password_format = crypt
password = $6$UyaAD2nZPdDfqbdY$cyl3DNdah1NZKQBNpHP6KVv66laWYb/Hsqj34xCkJCdUVoP9akdcj5EwcfXWFT.k1P/zgn6J/BJkv4DrjidK6/
```

`ari mkpasswd` の出力を、`ari.conf` にそのまま書けば、パスワードを平文で置かずに済む。

```console
$ asterisk -rx 'http show status'
HTTP Server Status:
Prefix:
Server: Asterisk/24.0.0
Server Enabled and Bound to 127.0.0.1:8088

Enabled URI's:
/phoneprov/... => Asterisk HTTP Phone Provisioning Tool
/metrics/... => Prometheus Metrics URI
/media/... => Media over Websocket
/ari/... => Asterisk RESTful API
/ws => Asterisk HTTP WebSocket

Enabled Redirects:
  None.

Path Restrictions:
  None.
$ asterisk -rx 'ari show status'
ARI Status:
Enabled: Yes
Output format: pretty
Auth realm: Asterisk REST Interface
Allowed Origins:
$ asterisk -rx 'ari show users'
r/o?  ACL?  Username
----  ----  --------
No    No    alice-app
```

`/ari/...` が有効な URI に並び、`ari show users` に、`alice-app` が出る。

## REST API を呼ぶ

ARI の認証は HTTP の Basic 認証である。`curl` の `-u` で、ユーザー名とパスワードを渡す。

```console
$ bash -c "curl -s -u alice-app:ari-secret-1 http://127.0.0.1:8088/ari/asterisk/info | jq '{version: .system.version, build: .build.options}'"
{
  "version": "24.0.0",
  "build": "OPTIONAL_API"
}
$ curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8088/ari/asterisk/info
401
```

認証を付けると、Asterisk の情報が JSON で返る（ここでは、`jq` で、一部だけを取り出した）。付けないと 401 になる。

alice の電話を登録して、エンドポイントの一覧を取る。

```console
$ curl -s -u alice-app:ari-secret-1 http://127.0.0.1:8088/ari/endpoints
[
  {
    "technology": "PJSIP",
    "resource": "alice",
    "state": "online",
    "channel_ids": []
  },
  {
    "technology": "PJSIP",
    "resource": "bob",
    "state": "offline",
    "channel_ids": []
  },
  {
    "technology": "PJSIP",
    "resource": "carol",
    "state": "offline",
    "channel_ids": []
  }
]
```

alice の `state` が `online` で、登録のない bob と carol が `offline` である。`channel_ids` は、そのエンドポイントを使っているチャンネルの一覧である。

## API の一覧

API の定義は Swagger の形式（JSON）で、Asterisk 自身が返す。

```console
$ bash -c "curl -s -u alice-app:ari-secret-1 http://127.0.0.1:8088/ari/api-docs/resources.json | grep '\"path\"'"
      "path": "/api-docs/asterisk.{format}",
      "path": "/api-docs/endpoints.{format}",
      "path": "/api-docs/channels.{format}",
      "path": "/api-docs/bridges.{format}",
      "path": "/api-docs/recordings.{format}",
      "path": "/api-docs/sounds.{format}",
      "path": "/api-docs/playbacks.{format}",
      "path": "/api-docs/deviceStates.{format}",
      "path": "/api-docs/mailboxes.{format}",
      "path": "/api-docs/events.{format}",
      "path": "/api-docs/applications.{format}",
```

`channels`、`bridges`、`playbacks`、`recordings`、`endpoints` など、操作する対象ごとに、API がまとまっている。それぞれの定義も `/ari/api-docs/channels.json` のような URL で、取れる。

## 気をつけること

**ARI のユーザーに、`read_only=no` を与えると、そのパスワードを知る人は、PBX の通話を、自由に制御できる。** 発信させる、通話を盗み聞きする（`POST /channels/{id}/snoop`）、通話を切る、といった操作ができる。パスワードは、推測しにくいものにし、HTTP サーバーは、`127.0.0.1` で待ち受けるか、TLS と接続元の制限をかけて公開する。参照だけで足りるアプリケーションには、`read_only=yes` のユーザーを使う。
