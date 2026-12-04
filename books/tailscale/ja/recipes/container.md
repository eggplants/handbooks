# コンテナを tailnet に参加させる

Docker で動かすアプリケーションを、tailnet の中のノードにしたい。Tailscale は、公式のイメージ（`tailscale/tailscale`）を配っている。このイメージは、環境変数を読んで、`tailscaled` を起動し、tailnet に参加させる。

## 手順

コンテナで使う auth key は使い捨てのコンテナなら、`--ephemeral` にしておく。コンテナが消えたあとのノードが、一覧に残らなくなる（[「ノードの登録: Web 認証と auth key」](../headscale/register.md)）。

```console
$ headscale preauthkeys create --user 1 --ephemeral --expiration 1h
hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
```

環境変数の `TS_AUTHKEY` に鍵、`TS_HOSTNAME` にノードの名前を渡す。headscale につなぐので、`tailscale up` に渡す引数を、`TS_EXTRA_ARGS` で指定する。

```console
$ docker run -d --name app --network internet --ip 198.51.100.30 --add-host hs:198.51.100.2 -e TS_AUTHKEY=hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx -e TS_HOSTNAME=app -e TS_EXTRA_ARGS=--login-server=http://hs:8080 -e TS_STATE_DIR=/var/lib/tailscale tailscale/tailscale:v1.104.7
6c7202c8a7ccbdcf912f231409ac2071618f2aaa2b98e1bae7f6e145fb4b50bf
$ docker exec app tailscale --socket=/tmp/tailscaled.sock status
100.64.0.1  app  alice  linux  -  
```

イメージのコンテナは、既定ではユーザー空間モード（TUN なし）で動くので、`--cap-add` も `/dev/net/tun` も要らない。`tailscale` コマンドは、ソケットの場所（`/tmp/tailscaled.sock`）を、`--socket` で渡す。

## 環境変数

イメージが読む主な環境変数は、次のとおりである。

| 環境変数 | 内容 |
|---|---|
| `TS_AUTHKEY` | ログインに使う auth key。`file:` で始めると、鍵が入ったファイルのパスになる |
| `TS_HOSTNAME` | ノードの名前 |
| `TS_EXTRA_ARGS` | `tailscale up` に渡す引数 |
| `TS_TAILSCALED_EXTRA_ARGS` | `tailscaled` に渡す引数 |
| `TS_STATE_DIR` | 状態を置くディレクトリ。コンテナを作り直しても残すには、ボリュームにする |
| `TS_USERSPACE` | ユーザー空間モードで動かす。既定は有効 |
| `TS_ROUTES` | 広告するサブネットの経路 |
| `TS_ACCEPT_DNS` | tailnet の DNS の設定を使う |
| `TS_SOCKS5_SERVER` | SOCKS5 のプロキシの待ち受けアドレス |
| `TS_AUTH_ONCE` | 未ログインのときだけログインする。既定は、起動のたびにログインし直す |

## 変形と注意

- **状態のディレクトリをボリュームにしないと、コンテナを作り直すたびに、新しいノードとして登録される。** 一時的なノードなら、それでよい。IP アドレスを変えたくないなら、ボリュームにして、`TS_AUTH_ONCE=true` にする
- アプリケーションのコンテナの通信を、tailnet に出すには、同じネットワークの名前空間を共有する（`--network container:<名前>`）か、`TS_SOCKS5_SERVER` を使う
- Docker Compose では `tailscale` のコンテナと、アプリケーションのコンテナを、組にして書く
