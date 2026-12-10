# ARTEX の導入

導入の方法は四つある。Docker Compose で公式のイメージを動かす方法、ソースからイメージを作る方法、配布のバイナリを直接動かす方法、導入スクリプトに任せる方法である。どれで始めても、起動したあとの手順は同じになる。

本書の実行例はソースからビルドしたイメージで動かした。公式のイメージ `ghcr.io/jiwoochris/artex-global` は第三者が公開するバイナリで、本書の検証では取得していない。上流の Docker Hub のイメージ `autumn27/artex` は取り下げられたので、`docker compose up -d` の手順が使えるのは、global edition のイメージを指す Compose ファイルだけである。

## Docker Compose

リポジトリをクローンして、本書の対象のバージョンに合わせる。`.env.example` を `.env` にコピーして、`POSTGRES_PASSWORD` を書き換える。

```console
$ git clone https://github.com/jiwoochris/artex-global.git
$ cd artex-global
$ git checkout v0.3.15-global.1
$ cp .env.example .env
```

`.env` の `ARTEX_TAG` は、既定が `latest` である。本書と同じバージョンに固定するなら、`ARTEX_TAG=v0.3.15-global.1` と書く。`docker compose config --images` で、起動するイメージを取得せずに確かめられる。

```console
$ docker compose config --images
ghcr.io/jiwoochris/artex-global:v0.3.15-global.1
postgres:16-alpine
```

確かめたら、起動する。

```console
$ docker compose up -d
```

Compose は PostgreSQL 16 と ARTEX の二つのコンテナを起動する。画面と API の 8787 番、プロキシの 8788 番はホストの 127.0.0.1 にだけ公開される。別のマシンから直接つなぐなら `.env` に `ARTEX_BIND=0.0.0.0` と書くが、その前に初回設定を済ませる。理由は[「アクセスの制限: バインドアドレスと CORS」](../ops/network.md)にある。リポジトリの `data/` と `skills/` がコンテナの `/app/data` と `/app/skills` にマウントされるので、コンテナを作り直しても残る。

## ソースからイメージをビルドする

公式のイメージを使わずに、同じ内容を自分でビルドできる。リポジトリの `Dockerfile` はコンパイル済みのバイナリを `COPY` するだけの実行専用なので、そのままではビルドできない。ソースから画面と Go のバイナリを作る三段のビルドを、リポジトリの直下に `Dockerfile.local` として置く。

```dockerfile
# syntax=docker/dockerfile:1
FROM node:22-bookworm AS web
WORKDIR /src/web
COPY web/package.json web/package-lock.json ./
RUN npm ci --include=dev --no-audit --no-fund
COPY web/ ./
RUN npm run build:static

FROM golang:1.26-bookworm AS gobuild
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN rm -rf server/webui/dist && mkdir -p server/webui/dist
COPY --from=web /src/web/out/ server/webui/dist/
RUN CGO_ENABLED=0 go build -tags embedui \
    -ldflags "-s -w -buildid= -X main.version=0.3.15-global.1" \
    -o /out/artex ./cmd/artex

FROM python:3.12-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates ripgrep curl wget vim git jq unzip \
      dnsutils iputils-ping netcat-openbsd inetutils-telnet whois nmap \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY --from=gobuild /out/artex /app/artex
COPY start.sh /app/start.sh
COPY skills/ /app/skills/
RUN chmod +x /app/artex /app/start.sh
VOLUME ["/app/data"]
EXPOSE 8787 8788
ENTRYPOINT ["/app/start.sh"]
CMD ["-addr", ":8787", "-proxy", ":8788"]
```

公式の `Dockerfile` から省いたのは、Node.js 20 と Playwright（ブラウザを操作する MCP、CLI、Chromium）の導入である。ブラウザを使う道具が要るときは、公式の `Dockerfile` の該当する `RUN` を足す。

```console
$ docker build -f Dockerfile.local -t artex:0.3.15-global.1 .
...
#30 naming to docker.io/library/artex:0.3.15-global.1 done
#30 unpacking to docker.io/library/artex:0.3.15-global.1
#30 unpacking to docker.io/library/artex:0.3.15-global.1 2.3s done
#30 DONE 10.5s
```

イメージは 531 MB になった。ビルドには `-tags embedui` が要る。付けないと画面が埋め込まれず、API だけのバイナリになる。

PostgreSQL と ARTEX を、同じネットワークで起動する。`-v "$PWD/data:/app/data"` の `data/` にはタスクの作業ファイル、通信の記録（CA 証明書と SQLite の索引を含む）、エージェントの会話の記録が置かれる。

```console
$ docker network create artex-net
$ docker run -d --name pg --network artex-net \
    -e POSTGRES_USER=artex -e POSTGRES_PASSWORD=change-me -e POSTGRES_DB=artex \
    -v artex-pgdata:/var/lib/postgresql/data postgres:16-alpine
$ docker run -d --name artex --network artex-net -p 127.0.0.1:8787:8787 \
    -e ARTEX_PG_DSN='postgres://artex:change-me@pg:5432/artex?sslmode=disable' \
    -v "$PWD/data:/app/data" artex:0.3.15-global.1
```

接続先の PostgreSQL は DSN（`ARTEX_PG_DSN`）か、`config.json` の `database` の項目で指定する。どちらも指定しないと、起動に失敗する。

## 配布のバイナリを直接動かす

リリースのページから、自分の OS と CPU の zip と `SHA256SUMS` を取得し、チェックサムを確かめてから展開する。

```console
$ sha256sum -c SHA256SUMS --ignore-missing
$ unzip artex-0.3.15-global.1-linux-amd64.zip
$ cd artex-0.3.15-global.1-linux-amd64
```

zip には `artex` のバイナリ、起動用の `start.sh`（Windows は `start.bat`）、`skills/`、`config.example.json`、`README.md` が入っている。`config.example.json` を `config.json` にコピーして、`database` の接続先を書き換える。同梱の `skills/` を使うなら、`skill_dir` の行は消すか、空にする（例のファイルの値 `/opt/artex/skills` は、コンテナの中のパスである）。`config.json` に置けるのは、`database`、`skill_dir`、`language` の三つだけである。LLM の設定は環境変数か画面で行う。`database` の `port` の例は 5432 ではなく 5433 なので、自分の PostgreSQL に合わせて直す。

```console
$ cp config.example.json config.json
$ ./start.sh
```

`artex` を直接実行せず、`start.sh` から起動する。`start.sh` は `artex` が終了したときの終了コードを見て、0 なら終わり、75 なら更新やロールバックのために即座に起動し直し、それ以外ならバックオフを挟んで起動し直す。画面からの更新はこの再起動に頼っているので、`artex` を直接動かすと、更新のあとに起動し直されない。

ソースから Go のバイナリだけを作るなら、画面を先にビルドして埋め込む。

```console
$ cd web && npm ci && npm run build:static && cd ..
$ rm -rf server/webui/dist && mkdir -p server/webui/dist
$ cp -a web/out/. server/webui/dist/
$ CGO_ENABLED=0 go build -tags embedui -o artex ./cmd/artex
```

シェルに `NODE_ENV=production` が設定されていると、`npm ci` が開発用の依存を飛ばして、画面のビルドが `Cannot find module '@tailwindcss/postcss'` で失敗する。`npm ci --include=dev` とする。

## 導入スクリプト

`install.sh` は、まず「すべて Docker」と「ローカルでコンパイルして実行」のどちらかを選ばせる。「すべて Docker」を選んだとき（「ローカルでコンパイルして実行」で、データベースを Docker で起動するときも）、Docker と Docker Compose があるかを調べる。Linux で見つからなければ、確認を取ったうえで `https://get.docker.com` のスクリプトを実行して Docker を入れ、`sudo` でユーザーを `docker` グループに加える。macOS では Docker Desktop を入れるよう促して終わる。

「すべて Docker」を選ぶと、`.env` がなければ作って、PostgreSQL のパスワード（空欄なら無作為に生成する）と Anthropic の API キー（空欄でもよい）を尋ね、イメージを取得して起動する。`.env` が既にあれば、そのまま使い、何も尋ねない。「ローカルでコンパイルして実行」を選ぶと、データベースに既存の PostgreSQL を使うか、Docker で一つ起動するかを選び、接続先を `config.json` に書く。Go が入っていなければ、ここで止まる。Go のバージョンは調べないが、1.26 以降が要る。Go が入っていれば、`npm` があるときは画面を埋め込んだバイナリを、ないときは API だけのバイナリをビルドし、`./artex` を直接起動する。`start.sh` を通さないので、画面からの更新のあとに起動し直されない。質問の文言は韓国語である。ホストに Docker を入れて `sudo` を使う処理を含むので、本書ではこのスクリプトを実行していない。

## 起動を確かめる

起動すると、ログに設定トークンとリッスンの行が出る。トークンの値はここでは伏せた。Compose で起動したときは、`docker logs artex` の代わりに `docker compose logs artex` を使う。

```console
$ docker logs artex 2>&1 | grep -E 'Setup token:|backend listening'
2026/12/09 20:30:48 [auth] the admin password has not been set yet. Setup token: XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
2026/12/09 20:30:48 ARTEX 0.3.15-global.1 backend listening on :8787 (data=/app/data, workers=3)
```

ブラウザで `http://127.0.0.1:8787` を開くと、初回設定の画面に移る。続きは[「初回設定: 管理者のパスワードを決める」](../basics/setup.md)で行う。
