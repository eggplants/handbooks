# `docker network create --internal` で閉じた検証環境を作る

ARTEX がどこへ通信するかは、LLM が決める。モデルが URL を一つ取り違えれば、ツールはその URL に向かう。タスクの制約はプロンプトに足される文にすぎない（[「タスクを作る: 目標、スコープ、制約」](../tasks/create.md)）。資産のブロックは資産の登録と計画の作成の入り口でだけ働く（[「Asset blocking: 触れてはいけない対象を除く」](../assets/blocking.md)）。ツールの実行を止めるルール（[「Intercept rules: ツールの実行を止めて確かめる」](../safety/intercept-rules.md)）も、ARTEX の中の判断である。どれも、通信の経路を閉じてはいない。判断に頼らずに、外へ出ないと言い切れるのは、経路そのものを閉じたときだけである。

Docker の `--internal` を付けたネットワークは、外へ出る経路を持たない。ARTEX、データベース、標的、モデルを、その中に置けば、ARTEX が何をしても、通信はその中で完結する。本書で ARTEX を動かした実行例は、この形の閉じた環境で動かした。

![閉じた検証環境の構成図。内部ネットワーク artex-lab の中に、ARTEX、スタブの LLM、PostgreSQL、標的の acme-shop が置かれる。ホストの 127.0.0.1:8787 は、gw（nginx）を通って、ARTEX の 8787 番に届く。内部ネットワークからインターネットへの経路はなく、外のモデルの API、GitHub、DNS には届かない](../images/isolated-lab.svg)

動作の確認は rootless モードの Docker 29.10.1 で行った。rootful の Docker では、細部の出力が違うことがある。

以降で使うイメージ `artex:0.3.15-global.1` は、[「ARTEX の導入」](../intro/install.md)で、`Dockerfile.local` から作ったものである。

## 閉じたネットワークを作る

```console
$ docker network create --internal artex-lab > /dev/null
$ docker network inspect -f '{{.Internal}}' artex-lab
true
```

このネットワークにつないだコンテナからは、名前が引けず、IP アドレスにも届かない。内部の相手には名前で届く。ARTEX のイメージの `curl` で、確かめた。

```console
$ docker run --rm --network artex-lab --entrypoint curl \
    artex:0.3.15-global.1 -sS -m 5 https://example.com
curl: (6) Could not resolve host: example.com
$ docker run --rm --network artex-lab --entrypoint curl \
    artex:0.3.15-global.1 -sS -m 5 http://1.1.1.1/
curl: (7) Failed to connect to 1.1.1.1 port 80 after 0 ms: Couldn't connect to server
```

名前の解決も、IP アドレスへの接続も、失敗した。名前の解決の失敗は ARTEX のログでは `lookup api.github.com on 127.0.0.11:53: server misbehaving` のように見える。`127.0.0.11` は、Docker が各コンテナに置く名前の解決の窓口である。

## 標的を置く

標的は静的なページを返すだけの、小さなサーバーにする。脆弱性は仕込まない。ARTEX のイメージには Python 3 が入っているので、同じイメージを借りて動かす。新しいイメージは要らない。

```python
"""A fictional shop for tests. Static pages only."""
from http.server import BaseHTTPRequestHandler as Base
from http.server import ThreadingHTTPServer

HTML = "text/html"
PAGES = {
    "/": (HTML, "<h1>Acme Shop</h1><a href=/about>About</a>"),
    "/about": (HTML, "<p>A fictional store for testing.</p>"),
    "/robots.txt": ("text/plain", "User-agent: *\nDisallow:\n"),
}

class Handler(Base):
    def do_GET(self):
        path = self.path.split("?")[0]
        kind, body = PAGES.get(path, (None, None))
        if body is None:
            self.send_error(404)
            return
        data = body.encode()
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        print(self.address_string(), fmt % args, flush=True)

ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
```

作業のディレクトリに、`lab/` と `data/` を作る。`lab/` には、このファイルを `target.py` として置く。スタブ（`stub_llm.py` と `script.py`）も、同じ `lab/` に置く。書き方は [「モデルなしで画面と流れを確かめる」](stub-llm.md)にある。`data/` は、ARTEX の作業ファイルの置き場である。

```console
$ mkdir lab data
```

## 四つのコンテナを起こす

データベース、標的、スタブ、ARTEX の順に起こす。どの `docker run` もコンテナの ID を一行表示して戻る。

```console
$ docker run -d --name pg --network artex-lab \
    -e POSTGRES_USER=artex -e POSTGRES_PASSWORD=labpass \
    -e POSTGRES_DB=artex \
    -v artex-pgdata:/var/lib/postgresql/data postgres:16-alpine
```

```console
$ docker run -d --name acme-shop --network artex-lab \
    -v "$PWD/lab:/lab:ro" --entrypoint python3 \
    artex:0.3.15-global.1 /lab/target.py
```

```console
$ docker run -d --name llm --network artex-lab \
    -v "$PWD/lab:/lab" --entrypoint python3 \
    artex:0.3.15-global.1 /lab/stub_llm.py
```

標的には `lab/` を読み取り専用（`:ro`）で、スタブには書き込み可能で渡す。スタブは要求の記録を `lab/requests.jsonl` に書くからである。

ARTEX にはデータベースの接続（`ARTEX_PG_DSN`）と、スタブへの接続を、環境変数で渡す。`ARTEX_LLM_STREAM=false` は、スタブがストリーミングに答えないための設定である。`OPENAI_API_KEY` の値は、スタブが確かめないので、偽の文字列でよい。`ARTEX_ADMIN_PASSWORD` は、初回設定の画面を省くための、使い捨てのパスワードである。パスワードがデータベースにまだ保存されていないときだけ読まれるので、二回目以降の起動では値を変えても効かない。値は `docker inspect` で見えるので、検証環境だけの方法である。

```console
$ docker run -d --name artex --network artex-lab \
    -v "$PWD/data:/app/data" \
    -e 'ARTEX_PG_DSN=postgres://artex:labpass@pg/artex?sslmode=disable' \
    -e ARTEX_ADMIN_PASSWORD=lab-password-1 \
    -e ARTEX_LLM_PROVIDER=openai \
    -e ARTEX_LLM_BASE_URL=http://llm:9000/v1 \
    -e ARTEX_LLM_MODEL=stub-model \
    -e OPENAI_API_KEY=sk-stub-not-a-real-key \
    -e ARTEX_LLM_STREAM=false \
    artex:0.3.15-global.1
```

起動には数秒かかる。ログで確かめる。

```console
$ docker logs artex 2>&1 | grep -E 'initialised|listening'
2026/12/10 00:24:32 [auth] initialised the admin password from environment variable ARTEX_ADMIN_PASSWORD (username ARTEX)
2026/12/10 00:24:32 ARTEX 0.3.15-global.1 backend listening on :8787 (data=/app/data, workers=3)
```

## ホストから画面を開く

ARTEX は、内部ネットワークにだけつながっている。`-p` で公開しても、ホストからは届かない。`-p` は、エラーにならずに受け付けられるが、働かない。標的のコンテナで、試した。

```console
$ docker run -d --name probe --network artex-lab \
    -p 127.0.0.1:19080:8080 -v "$PWD/lab:/lab:ro" \
    --entrypoint python3 artex:0.3.15-global.1 \
    /lab/target.py > /dev/null
$ curl -sS -m 5 http://127.0.0.1:19080/
curl: (7) Failed to connect to 127.0.0.1 port 19080 after 0 ms: Could not connect to server
$ docker port probe
$ docker rm -f probe > /dev/null
```

`docker port` は、何も表示しなかった。

そこで、中継のコンテナ `gw` を置く。`gw` は、既定のブリッジと内部ネットワークの両方につながる。ホストの `-p` はブリッジの側で受け、内部の ARTEX へ TCP で中継する。中継には nginx の `stream` を使う。次の設定を、作業のディレクトリに `gw.conf` として置く。

```nginx
events {}
stream {
  server {
    listen 8787;
    proxy_pass artex:8787;
  }
}
```

起動の順番に、注意が要る。nginx は起動のときに `artex` の名前を引く。内部ネットワークにつなぐ前に起動すると、名前が引けずに、終了する。

```console
$ docker run -d --name gw -p 127.0.0.1:8787:8787 \
    -v "$PWD/gw.conf:/etc/nginx/nginx.conf:ro" \
    nginx:alpine > /dev/null
$ docker logs gw 2>&1 | grep emerg | tail -n 1
nginx: [emerg] host not found in upstream "artex" in /etc/nginx/nginx.conf:5
$ docker ps -a --filter name=gw --format '{{.Status}}'
Exited (1) 3 seconds ago
$ docker rm -f gw > /dev/null
```

先に作って（`docker create`）、内部ネットワークにつないでから、起動する。

```console
$ docker create --name gw -p 127.0.0.1:8787:8787 \
    -v "$PWD/gw.conf:/etc/nginx/nginx.conf:ro" nginx:alpine
$ docker network connect artex-lab gw
$ docker start gw
```

つないだら、ホストの 8787 番から、ARTEX に届く。

```console
$ curl -s http://127.0.0.1:8787/api/health
{"ok":true,"service":"artex","version":"0.3.15-global.1"}
```

ブラウザで `http://127.0.0.1:8787` を開けば、画面が出る。ログインは、ユーザー名 `ARTEX`、パスワードは `ARTEX_ADMIN_PASSWORD` に渡した値である。API からの使い方は [「`curl` と `jq` で API からタスクを作る」](api-task.md)にある。

中継するのは、画面と API の 8787 番だけである。記録用のプロキシの 8788 番は画面を使うだけなら、要らない。

## 閉じていることを確かめる

`gw` を置いたあとも、ARTEX から外へは出られない。`gw` は、8787 番だけを ARTEX に中継する nginx で、ほかの通信を転送しないからである。ARTEX のコンテナの中から、確かめる。

```console
$ docker exec artex curl -sS -m 5 https://api.github.com
curl: (6) Could not resolve host: api.github.com
$ docker exec artex curl -sS -m 5 http://1.1.1.1/
curl: (7) Failed to connect to 1.1.1.1 port 80 after 0 ms: Couldn't connect to server
$ docker exec artex curl -sS -m 5 -o /dev/null \
    -w '%{http_code}\n' http://acme-shop:8080/
200
$ docker exec artex curl -sS -m 5 http://llm:9000/v1/models
{"object": "list", "data": [{"id": "stub-model", "object": "model"}]}
```

外へは届かず、標的とスタブには届く。ARTEX が、ほかのネットワークにつながっていないことも、確かめられる。

```console
$ docker inspect -f \
    '{{range $k,$v := .NetworkSettings.Networks}}{{$k}} {{end}}' artex
artex-lab
```

`gw` は、`artex-lab` と `bridge` の両方につながる。それが、意図した唯一の橋である。

## 片づける

```console
$ docker rm -f gw artex llm acme-shop pg > /dev/null
$ docker network rm artex-lab > /dev/null
```

データベースのボリューム `artex-pgdata` と、`data/`、`lab/`、`gw.conf` は残る。消すなら、`docker volume rm artex-pgdata` と、ディレクトリの削除を、別に行う。

## 閉じた環境の限界

`--internal` が閉じるのは、そのネットワークにつないだコンテナの、外への経路だけである。

- ARTEX のコンテナに、別のネットワークをつなぐと（`docker network connect`）、その経路が開く。`--network host` で起動しても、閉じていない。
- 同じ内部ネットワークのコンテナ同士は、自由に通信できる。標的と ARTEX を同じネットワークに置くのは意図したことだが、ARTEX のツールは `pg` や `llm` にもネットワークの上では届く。
- ワーカーの道具（`nmap` や `curl`）は、ARTEX と同じコンテナの中で動くので、同じ経路しか持たない。
- 外の LLM の API には届かない。モデルは同じネットワークに置く（[「OpenAI 互換のローカルモデルにつなぐ」](local-llm.md)）。
- 更新の確認（GitHub への問い合わせ）は、失敗する。画面はエラーを表示するだけで、動き続ける（[「更新: 自己更新とロールバック」](../ops/update.md)）。
- コンテナの外のことは変わらない。ホストのほかのコンテナや、別のネットワークへの経路は、このネットワークとは関係がない。

## 知っておくこと

- `docker network create --internal` で作ったネットワークは外への経路を持たない。名前の解決も、IP アドレスへの接続も、失敗する。
- 内部ネットワークでは、`-p` が受け付けられても、働かない。ホストから届くには、既定のブリッジにもつなぐ中継のコンテナが要る。
- nginx の中継は内部ネットワークにつないでから起動する。つなぐ前に起動すると、名前が引けずに終了する。
- ARTEX のコンテナは内部ネットワークだけにつなぐ。別のネットワークをつなぐと、閉じた環境ではなくなる。
- 閉じるのは、外への経路だけである。内側の標的、データベース、モデルには、ARTEX がそのまま届く。
