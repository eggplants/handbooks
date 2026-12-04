# `headscale` の導入

導入の方法は、公式の DEB パッケージ、リリースの実行ファイル、コンテナ、ソースからのビルドの四つある。公式のドキュメントは、Debian と Ubuntu なら DEB パッケージを勧めている。パッケージは、専用のユーザー、既定の設定、systemd のサービスを用意するからである。

## 動かすために必要なもの

headscale のドキュメントが示す前提は、次のとおりである。

- 公開用の IP アドレスを持つサーバー。IPv4 と IPv6 の両方があるとよい
- 443 番（HTTPS）で、クライアントに届くこと。HTTP や 443 番以外のポートでも動くが、クライアントが 443 番を前提にする場面があるので、本番では勧められていない
- 比較的新しい Linux か BSD
- headscale を動かす専用のユーザー

ポートは機能によって変わる。

| ポート | 用途 | 公開 |
|---|---|---|
| tcp/443 | クライアントからの接続。内蔵の DERP を使うときも必要 | する |
| tcp/80 | Let's Encrypt の HTTP-01 チャレンジ | 内蔵の ACME を使うときだけ |
| udp/3478 | STUN。内蔵の DERP を使うときに必要 | する |
| tcp/50443 | gRPC で遠隔操作するとき | 使うときだけ |
| tcp/9090 | メトリクスとデバッグ | しない |

## DEB パッケージ

リリースのページから、`.deb` を取得して、`apt` で入れる。

```console
$ HEADSCALE_VERSION="0.29.8"
$ HEADSCALE_ARCH="amd64"
$ wget --output-document=headscale.deb \
    "https://github.com/juanfont/headscale/releases/download/v${HEADSCALE_VERSION}/headscale_${HEADSCALE_VERSION}_linux_${HEADSCALE_ARCH}.deb"
$ sudo apt install ./headscale.deb
```

設定は `/etc/headscale/config.yaml` を編集し、サービスを再起動する。

```console
$ sudo systemctl restart headscale
$ sudo systemctl status headscale
```

## コンテナ

`docker.io/headscale/headscale:<バージョン>` のイメージがある。設定のディレクトリとデータのディレクトリをマウントして `serve` を実行する。

```console
$ mkdir -p ./headscale/{config,lib}
$ cd ./headscale
$ docker run \
    --name headscale \
    --detach \
    --read-only \
    --tmpfs /var/run/headscale \
    --volume "$(pwd)/config:/etc/headscale:ro" \
    --volume "$(pwd)/lib:/var/lib/headscale" \
    --publish 127.0.0.1:8080:8080 \
    --publish 127.0.0.1:9090:9090 \
    --health-cmd "CMD headscale health" \
    docker.io/headscale/headscale:0.29.8 \
    serve
```

このイメージには、シェルもデバッグ用の道具も入っていない。調べものには、`-debug` を付けた版（`headscale/headscale:0.29.8-debug`）を使う。コンテナを使う方法は、コミュニティが書いたもので、公式の開発者による検証は受けていないと、ドキュメントに注意書きがある。

## ソースからビルドする

Go があれば、リポジトリのタグから、実行ファイルを一つ作れる。本書の実行例はこの方法で `v0.29.8` をビルドしたものである。

```console
$ git clone --branch v0.29.8 https://github.com/juanfont/headscale
$ cd headscale
$ go build -o headscale ./cmd/headscale
```

## 導入を確かめる

`headscale version` がバージョンを出す。設定ファイルの検査は、`headscale configtest` が行う。

```console
$ headscale version
headscale version v0.29.8
commit: 5aeae67c551d681f79e14be45eddac093c604de8
build time: 2026-11-26T15:59:10Z
built with: go1.27.4 linux/amd64
$ headscale configtest
2026-12-04T13:35:06Z INF Opening database database=sqlite3 path=/var/lib/headscale/db.sqlite
$ headscale health
```

導入したあとは、ユーザーを作り、ノードを登録する（[「ノードの登録: Web 認証と auth key」](register.md)）。
