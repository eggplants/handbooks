# Docker イメージで使う

Dockerfile にも、ツールのバージョンが書かれている。`FROM node:24` と、`mise.toml` の `node = "24"`。イメージのビルドでも `mise.toml` を読めば、開発、CI、本番のイメージで、同じ設定からツールが入る。

## 公式のイメージ

mise のイメージは `ghcr.io/jdx/mise` と、Docker Hub の `jdxcode/mise` で公開されている。対応するのは `linux/amd64` と `linux/arm64` である。

| イメージ | タグの例 | 中身 |
|---|---|---|
| scratch | `2026.11.14` | 静的リンクした `mise` の実行ファイルと CA 証明書だけ。シェルはない。ほかのイメージに実行ファイルを写すために使う |
| Debian slim | `2026.11.14-debian` | Debian 13 に、`mise`、`ca-certificates`、`curl`、`git` を入れたもの。これをベースにしてビルドする |

どちらのイメージも、ツールは入っていない。`MISE_DATA_DIR` と `MISE_CONFIG_DIR` が `/mise` に設定されていて、`/mise/shims` が `PATH` に入っている。

## プロジェクトのツールを入れたイメージを作る

[「基本的な使い方」](../basics/README.md)の `~/src/hello` を、イメージにする。先に、イメージのプラットフォームを含めたロックファイルを作る。

```console
$ mise lock --platform linux-x64,linux-arm64
```

`Dockerfile` は、次のようになる。

```dockerfile
FROM ghcr.io/jdx/mise:2026.11.14-debian
WORKDIR /app
COPY mise.toml mise.lock ./
RUN mise trust && mise install --locked
COPY . .
CMD ["mise", "run", "test"]
```

設定ファイルだけを先に写し、`mise install` を独立したレイヤーにしている。こうすると、ソースコードを変えても、ツールのインストールはキャッシュから再利用される。ツールのレイヤーが作り直されるのは、`mise.toml` か `mise.lock` を変えたときだけになる。

`mise trust` は、写した設定を信頼する。この `mise.toml` には `[env]` があるので、信頼しないと読み込まれない。

ビルドして、動かす。

```console
$ docker build -q -t hello . >/dev/null && echo built
built
$ docker run --rm hello mise exec -- node --version
v24.22.3
$ docker run --rm hello
[test] $ node --test
✔ greet (0.653737ms)
ℹ tests 1
ℹ suites 0
ℹ pass 1
ℹ fail 0
ℹ cancelled 0
ℹ skipped 0
ℹ todo 0
ℹ duration_ms 58.167103
```

イメージの中でも、`mise.toml` のとおりのツールが入っている。

```console
$ docker run --rm hello mise ls
node     24.22.3  /app/mise.toml  24
ripgrep  16.0.0   /app/mise.toml  latest
```

## コンテナの中でコマンドを実行する

コンテナの中では、シェルへの組み込みは使わない。`CMD` や `ENTRYPOINT` で起動するプログラムは、対話的なシェルを通らないためである。方法は二つある。

- `mise exec --` か `mise run` を通す。`[env]` の環境変数も設定される。上の `CMD` はこの方法である。
- shim を使う。公式のイメージは `/mise/shims` を `PATH` に入れているので、`CMD ["node", "server.js"]` と書けば、shim が `mise.toml` のバージョンを選ぶ。

## ビルドに含めないもの

`COPY . .` は、ディレクトリの中身をすべてイメージに入れる。`mise.local.toml` のような、自分だけの上書きや秘密の値を含むファイルが入らないように、`.dockerignore` に書いておく。

```text
mise.local.toml
mise.*.local.toml
.git
```

## 自分のイメージに `mise` を入れる

ベースにするイメージが決まっているときは、scratch のイメージから実行ファイルだけを写す。写されるのは実行ファイルだけなので、CA 証明書と、mise のディレクトリの設定は、自分で用意する。

```dockerfile
FROM debian:13-slim
COPY --from=ghcr.io/jdx/mise:2026.11.14 /usr/local/bin/mise /usr/local/bin/mise
RUN apt-get update \
    && apt-get -y --no-install-recommends install ca-certificates git \
    && rm -rf /var/lib/apt/lists/*
ENV MISE_DATA_DIR="/mise"
ENV MISE_CONFIG_DIR="/mise"
ENV MISE_CACHE_DIR="/mise/cache"
ENV PATH="/mise/shims:$PATH"
WORKDIR /app
COPY mise.toml ./
RUN mise trust && mise install
COPY . .
```

この二つめの `Dockerfile` は公式ドキュメントの例にもとづくもので、本書ではビルドしていない。
