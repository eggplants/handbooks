# MikoPBX の導入

MikoPBX の Docker イメージは、コンテナを一つ起動するだけで Asterisk から管理画面までがそろう。ここではまず手元の PC で管理画面を開くところまでを試し、そのあとで電話機をつなぐための構成に進む。

## イメージ

本書では `ghcr.io/tkytel/mikopbx-docker` を使う。[tkytel/mikopbx-docker](https://github.com/tkytel/mikopbx-docker) が、MikoPBX のソースを Debian の上でビルドして公開しているイメージで、タグは MikoPBX のバージョンと同じである。

MikoPBX の開発元も `mikopbx/mikopbx`（Docker Hub）と `ghcr.io/mikopbx/mikopbx` でイメージを公開している。環境変数とボリュームの使い方はどのイメージでも変わらないので、本書の手順はイメージの名前を読み替えれば使える。

## 手元で管理画面を開いてみる

管理画面を見るだけなら、Web のポートだけを公開して起動すればよい。

```console
$ docker run -d -t --name mikopbx --hostname mikopbx --cap-add NET_ADMIN \
    -p 127.0.0.1:8080:80 -p 127.0.0.1:8443:443 \
    -v mikopbx_cf:/cf -v mikopbx_storage:/storage \
    ghcr.io/tkytel/mikopbx-docker:2026.9.5
a523cc5ee58625a462a946e5046ac1497e98e21987c23a1f29692557e869aabd
```

| オプション | 意味 |
|---|---|
| `-d`、`-t` | バックグラウンドで動かし、端末を割り当てる。起動の経過が `docker logs` で読める |
| `--cap-add NET_ADMIN` | ネットワークを設定する権限を与える。イメージに付属する `compose.yaml` にならった |
| `-p` | コンテナの 80 番と 443 番を、ホストの 8080 番と 8443 番で開く。`127.0.0.1:` を付けたので、ほかのマシンからは開けない |
| `-v` | 設定を置く `/cf` と、録音やログを置く `/storage` をボリュームにする |

起動には 40 秒ほどかかる。`docker logs` の末尾に次の表示が出れば、起動は終わっている。

```console
$ docker logs mikopbx | tail -17
++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
|               All services are fully loaded welcome                |
|                          MikoPBX 2026.9.5                          |
|            built on 2026-11-21 01:08:07 (x64) in Docker            |
++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
|                        Web Interface Access                        |
|                                                                    |
| Local Network Address:                                             |
| https://172.17.0.6                                                 |
|                                                                    |
| Web credentials:                                                   |
|    Login: admin                                                    |
|    Password: admin                                                 |
++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
| SSH access disabled!                                               |
|                                                                    |
++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
```

表示されているアドレスは、コンテナの中から見たアドレスである。ホストのブラウザでは公開したポートの `http://127.0.0.1:8080` を開く。ログイン名とパスワードはどちらも `admin` で、最初のログインのあとに変更を求められる（[「管理画面にログインする」](../basics/login.md)）。

この起動のしかたでは SIP と RTP のポートを公開していないので、ホストの外にある電話機はつながらない。電話機をつなぐには次の構成にする。

## 二つのボリューム

MikoPBX が書き込むデータは、二つのディレクトリに分かれている。

![コンテナを作り直しても、設定の /cf と、録音やログの /storage は残る](../images/docker-volumes.svg)

| ディレクトリ | 置かれるもの |
|---|---|
| `/cf` | 設定のデータベース（`/cf/conf/mikopbx.db`） |
| `/storage` | 通話の録音、通話履歴のデータベース、ログ、保留音、モジュール |

コンテナを削除しても、この二つが残っていれば、同じボリュームを付けて起動し直すだけで元の状態に戻る。MikoPBX の更新もこの性質を使い、新しいイメージでコンテナを作り直す（[「更新: イメージを入れ替える」](../maintenance/update.md)）。

## Docker Compose でホストのネットワークにつなぐ

電話機をつないで運用するときは、コンテナをホストのネットワークに直接つなぐ。SIP と RTP のポートを一つずつ公開する必要がなくなり、MikoPBX から接続元の IP アドレスがそのまま見える。

データはホストのディレクトリに置き、その持ち主として権限の小さいユーザーを作っておく。コンテナの中で管理画面を動かしているユーザー `www` の ID を、このユーザーに合わせるためである。

```console
$ sudo adduser --disabled-password --gecos "" www-user
$ sudo mkdir -p /var/spool/mikopbx/cf /var/spool/mikopbx/storage
$ sudo chown -R www-user:www-user /var/spool/mikopbx
```

`compose.yaml` は次のように書く。

```yaml
# compose.yaml
services:
  mikopbx:
    image: ghcr.io/tkytel/mikopbx-docker:2026.9.5
    container_name: mikopbx
    hostname: mikopbx
    network_mode: host
    cap_add:
      - NET_ADMIN
    tty: true
    restart: unless-stopped
    volumes:
      - /var/spool/mikopbx/cf:/cf
      - /var/spool/mikopbx/storage:/storage
    environment:
      - ID_WWW_USER=${ID_WWW_USER}
      - ID_WWW_GROUP=${ID_WWW_GROUP}
      - PBX_NAME=acme-pbx
      - PBX_TIMEZONE=Asia/Tokyo
      - SSH_PORT=2222
```

`ID_WWW_USER` と `ID_WWW_GROUP` には先ほど作ったユーザーの ID を起動のときに渡す。

```console
$ ID_WWW_USER="$(id -u www-user)" ID_WWW_GROUP="$(id -g www-user)" docker compose up -d
 Container mikopbx Creating 
 Container mikopbx Created 
 Container mikopbx Starting 
 Container mikopbx Started 
```

起動のログを見ると、コンテナの中の `www` の ID がホストのユーザーの ID に書き換えられている。

```console
$ docker compose logs | grep 'Updated user ID'
mikopbx  |    Updated user ID: 20778 → 1000
```

ホストのネットワークにつないだので、管理画面はホストの 80 番と 443 番で開く。ホストで別の Web サーバーが動いているなら、ポートを変える（[「ポートを変えて起動する」](../recipes/ports.md)）。

**ポートやタイムゾーンを変える環境変数は、最初の起動では設定に書き込まれるだけで、動作に反映されるのは次の起動からである。** 上の `compose.yaml` で起動した直後は、SSH のポートは 22 番のままで、時刻も既定のタイムゾーンで表示される。`docker compose restart` で一度再起動すると、SSH のポートが 2222 番に変わり、時刻が日本時間になる。環境変数の一覧は[「環境変数の一覧」](../appendix/env.md)にある。

## Docker 以外の導入方法

MikoPBX は Docker 以外の形でも配布されている。本書では扱わないので、公式のドキュメントへのリンクを挙げる。

| 方法 | 内容 |
|---|---|
| ISO イメージ | 実機や仮想マシン（VMware、VirtualBox、Hyper-V、Proxmox など）に入れる。[リリースページ](https://github.com/mikopbx/Core/releases)から取得する |
| LXC | Proxmox のコンテナとして動かす |
| クラウド | AWS、Google Cloud、Microsoft Azure などのイメージから起動する |

手順は <https://docs.mikopbx.com/mikopbx/english/> の「Installation」にある。
