# アクセスの制限: バインドアドレスと CORS

パスワードを持たない `curl` から、ARTEX の 8788 番ポートを、プロキシとして使ってみた。検証用ネットワークの標的 `acme-shop` への `GET` が、そのまま通って `200` が返り、Traffic の一覧には、見覚えのない一行が増えた。誰がつないだのかを示す印は、どこにもなかった。

```console
$ curl -s -x http://127.0.0.1:8788 -o /dev/null -w '%{http_code}\n' http://acme-shop:8080/
200
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/traffic?size=1' \
    | jq -c '.exchanges[] | {id, method, host, status, ts}'
{"id":"1796858686-0023","method":"GET","host":"acme-shop","status":200,"ts":"2026-12-09T23:24:46Z"}
```

検証環境ではポートの転送用のコンテナを挟んだので、ホスト側のポートは 18788 番だった。公式の Compose なら、`127.0.0.1:8788` になる。ARTEX に ID とパスワードを求められるのは、8787 番の画面と API だけで、8788 番は、届く相手に、誰にでも開いている。

## 入口は三つある

| 入口 | 既定の公開 | 守っているもの |
|---|---|---|
| 8787 番 | ホストの `127.0.0.1` だけ | 画面と API。JWT。初回設定の前は、設定トークン |
| 8788 番 | ホストの `127.0.0.1` だけ | 通信を記録するプロキシ。**守るものは何もない** |
| PostgreSQL | 公開しない | 接続の DSN（ユーザー名とパスワード） |

Compose の定義は 8787 番を `${ARTEX_BIND:-127.0.0.1}:8787:8787`、8788 番を `127.0.0.1:8788:8788` と公開する。`ARTEX_BIND` を変えても、動かせるのは 8787 番だけである。PostgreSQL のポートは、公開の指定がない。本書の `docker run` の例も 8787 番だけを `127.0.0.1` に公開した（[「ARTEX の導入」](../intro/install.md)）。

## `-addr` と、初回設定の警告

ARTEX の待ち受けは起動のオプションで決まる。

| オプション | 既定 | 働き |
|---|---|---|
| `-addr` | `127.0.0.1:8787` | 画面と API の待ち受け。既定では、同じ計算機からだけつながる。ほかのホストに出すなら、`:8787` と書く |
| `-proxy` | `127.0.0.1:8788` | 通信を記録するプロキシの待ち受け。空にすると、記録を使わない |
| `-data` | 実行ファイルの隣の `data/` | データのディレクトリ |

Docker のイメージはコンテナの中で `-addr :8787 -proxy :8788` と指定して起動する（`CMD`）。コンテナの外にどう見せるかは、`docker run -p` や Compose の `ports` が決める。コンテナの中の待ち受けを、`127.0.0.1` に変えると、公開したポートにも届かなくなる。

管理者のパスワードがまだない状態で、待ち受けがこの計算機の中だけでないなら、起動のログに警告が出る。

```console
$ docker logs artex 2>&1 | grep 'warning'
2026/12/09 23:20:16 [auth] warning: the admin password has not been set yet and the server is bound to ":8787", so other hosts can connect. Initialisation still requires the setup token, but do not expose this port to external networks until initial setup is complete (default 127.0.0.1:8787)
```

警告が出る条件は、パスワードが未設定で、`-addr` が `localhost` か、ループバックの IP（`127.0.0.1`、`[::1]`）ではないときである。`:8787` と `0.0.0.0:8787` もすべてのインターフェースなので、警告の対象になる。コンテナの中の待ち受けは最初から `:8787` なので、Docker では初回設定の前に、この行が必ず出る。この行はホスト側の公開を見直す合図として読む。初回設定を終えるまで、`ARTEX_BIND=0.0.0.0` や `-p 8787:8787` は使わない。パスワードを決めたあとは、この警告は出ない。

## 8788 番のプロキシ

記録用のプロキシはエージェントの通信を受けて記録する。同じ口はエージェントではない相手にも、同じように開いている。上の例のとおり、`HTTP_PROXY` に 8788 番を指定した相手の要求は、ARTEX から標的に出ていき、応答が返り、Traffic に残る。「Traffic Capture」のスイッチがオフでも同じである。検証環境でスイッチをオフにして、ホストから 8788 番へ要求を送ると、記録が 1 件増えた（`/api/traffic` の `enabled` は `false` のままだった）。スイッチが決めるのは、エージェントがこのプロキシを使うかどうかだけで、プロキシは、起動のときから、届いた通信をすべて記録する。8788 番に届く相手は ARTEX から見えるネットワークの中を、踏み台にして使える。

- 8788 番は `0.0.0.0` に公開しない。Compose の既定の `127.0.0.1:8788:8788` のままにする。
- ARTEX と同じ Docker ネットワークに、信頼できないコンテナを置かない。同じネットワークのコンテナはポートの公開に関係なく、`artex:8788` に直接つなげる。検証環境でも、別のコンテナ（`acme-shop`）から `curl -x http://artex:8788` で、`200` が返った。
- 記録を使わないなら、`-proxy ''` を付けて起動する。Docker では、引数が `CMD` ごと置き換わるので、`-addr :8787 -proxy ''` と、両方を渡す。`-proxy ''` だけを渡すと、`-addr` が既定の `127.0.0.1:8787` に戻り、公開したポートに届かなくなる。8788 番の待ち受けがなくなり、`/api/traffic` は、`{"enabled":false,"exchanges":[]}` を返す。このとき、設定の「Traffic Capture」のスイッチは、オンにすること自体はできて、`traffic_capture` も `true` になったが、`/api/traffic` は `enabled` が `false` のままだった。

## CORS

`/api/` が、ほかのオリジンのブラウザから呼ばれるのを、許可リストで制限している。ARTEX が内蔵する画面は、同じオリジンから API を呼ぶので、リストに入れる必要がない。リストは、`dev.sh` が起動する開発用の画面（`http://localhost:5173`）と、画面だけを別のホストに置く構成のためにある。

リストは環境変数 `ARTEX_CORS_ORIGINS` に、コンマ区切りで書く。未設定なら、`http://localhost:5173` と `http://127.0.0.1:5173` だけを許す。設定すると、この既定のリストは、置き換わる。`*` は、すべてのオリジンを許す。

| 設定 | `http://localhost:5173` | `https://ui.example.com` | `http://evil.example` |
|---|---|---|---|
| 未設定 | 許可 | 拒否 | 拒否 |
| `https://ui.example.com` | 拒否 | 許可 | 拒否 |
| `*` | 許可 | 許可 | 許可 |

許可は応答の `Access-Control-Allow-Origin` に、そのオリジンが返ることで見分ける。未設定のままの ARTEX に、許可されないオリジンで、同じ `GET` を送ると、`Vary: Origin` だけが返る。

```console
$ curl -s -D - -o /dev/null -H 'Origin: http://localhost:5173' http://127.0.0.1:8787/api/health | grep -i '^access-control-allow-origin'
Access-Control-Allow-Origin: http://localhost:5173
$ curl -s -D - -o /dev/null -H 'Origin: http://evil.example' http://127.0.0.1:8787/api/health | grep -ci '^access-control-allow-origin'
0
```

ソースのコメントによると、以前は、すべてのオリジンに `*` を返していた。そのため、運用者が開いた別のウェブページが、初期化の前の ARTEX に `POST /api/auth/init` を送り、応答からトークンを読めた。いまの許可リストはこの経路を塞ぐ。

CORS は、ブラウザが守る約束である。`curl` やスクリプトはこの制限を受けない。誰が API を呼べるかを決めるのは、JWT と、待ち受けのアドレスである。

## リバースプロキシの後ろに置く

HTTPS で公開したいときは、ARTEX の前に、nginx などのリバースプロキシを置く。README が勧める形は、外には 443 番だけを開き、8787 番は内側に残す。画面とライブのストリームは、同じオリジンの 8787 番から返るので、画面側に設定を足す必要はない。README の例に、`X-Forwarded-For` の行を足した設定は次のとおりである。

```nginx
server {
    listen 443 ssl;
    server_name your.domain.example;
    # ssl_certificate / ssl_certificate_key ...

    location / {
        proxy_pass http://127.0.0.1:8787;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-For $remote_addr;

        proxy_buffering off;
        proxy_cache off;
        proxy_read_timeout 3600s;
        proxy_http_version 1.1;
        proxy_set_header Connection "";
    }
}
```

検証では TLS の行を除き、待ち受けを 80 番にして、`proxy_pass` を ARTEX のコンテナ名にして動かした。README が「バッファリングを切る」と書くのは、ライブのストリーム（SSE）がバッファに溜まると、ブラウザに届かなくなるからである。nginx では、ARTEX がストリームの応答に `X-Accel-Buffering: no` を付けるので、`proxy_buffering off` を外しても、20 秒おきの接続維持の行は、届いた。ただし、このヘッダーを見ない別のリバースプロキシでは、設定で切る必要がある。

### 接続元が、すべて同じに見える

ログインの失敗を数えるときの接続元は、TCP の相手のアドレスだけで決まる。`X-Forwarded-For` は、クライアントが自由に書けるので、数えるのには使わない。リバースプロキシの後ろでは、すべてのクライアントがプロキシのアドレスとして数えられる。一人が間違え続けると、ほかの人の正しいログインも止まる。

次の実験は別に立てた ARTEX（起動のときに `ARTEX_ADMIN_PASSWORD` でパスワードを決めておく）の前に、nginx のコンテナ `rp` を、同じネットワークで置いて行った。本文の `docker logs artex` はその ARTEX のコンテナに読み替える。

```console
$ for i in 1 2 3 4 5; do curl -s -o /dev/null -w '%{http_code} ' -X POST -H 'Content-Type: application/json' \
    http://rp/api/auth/login -d '{"username":"ARTEX","password":"wrong-password"}'; done
401 401 401 401 401
$ curl -s -w ' [%{http_code}]\n' -X POST -H 'Content-Type: application/json' \
    http://rp/api/auth/login -d '{"username":"ARTEX","password":"lab-password-2"}'
{"error":"Too many failed attempts. Try again later"}
 [429]
```

最初の `for` は ARTEX のコンテナの中から、プロキシの `rp` を通して送った。二つめは別のコンテナ（`acme-shop`）から送った、正しいパスワードのログインで、これも `429` だった。同じコンテナから、プロキシを通さずに ARTEX の 8787 番へ直接送ると、`200` で、ログインできた。冷却は 5 回の失敗のあとの 30 秒から始まり、失敗を重ねるたびに倍になって、最大 10 分である。

ARTEX は `X-Forwarded-For` を、ログの行にだけ載せる。プロキシの後ろにいる本当のクライアントは、ログで確かめる。

```console
$ docker logs artex 2>&1 | grep 'login failed' | tail -2
2026/12/09 23:22:20 [auth] login failed (client=172.19.0.15:55816 (X-Forwarded-For: 172.19.0.14))
2026/12/09 23:22:21 [auth] login failed (client=172.19.0.15:55828 (X-Forwarded-For: 172.19.0.14))
```

`client=` の値が、プロキシのアドレス（TCP の相手）で、括弧の中が、プロキシが付けた本当の接続元である。nginx の設定で、`X-Forwarded-For` を `$remote_addr` で上書きしたのは、クライアントが偽の値を差し込めないようにするためである。

### アクセスログに、トークンが残る

画面はライブのストリームをブラウザの `EventSource` で受ける。`EventSource` には、ヘッダーを付けられないので、画面は、トークン（JWT）を、URL の `?token=` に付ける。ソースの `sseUrl` と、サーバー側の `extractToken` による。有効期間は 7 日である。nginx の既定のログ形式はクエリ文字列を含む URL を、そのまま記録するので、ログにトークンが残る。アクセスログを、ほかの人と共有しない。トークンを無効にするには、パスワードを変える。署名の鍵がパスワードのハッシュと結びついているので、変更の前に発行されたトークンは、すべて使えなくなる（[「パスワードを忘れたとき」](password.md)）。

## 知っておくこと

- 初回設定は ARTEX を外に出す前に終える。パスワードがない ARTEX は、設定トークンを知る人が先に決めたものになる。
- 8788 番は公開しない。同じネットワークの信頼できないコンテナからも、遠ざける。
- 画面を外に出すなら、HTTPS のリバースプロキシの後ろに置き、`X-Forwarded-For` を上書きする。
- ログインの制限はプロキシの後ろでは全員で一つになる。
- `ARTEX_CORS_ORIGINS` は、画面を別のオリジンに置くときだけ設定する。内蔵の画面には要らない。`*` は、使わない。
