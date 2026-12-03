# ポートを変えて起動する

MikoPBX をホストのネットワークにつなぐと、管理画面はホストの 80 番と 443 番を使う。同じホストで Web サーバーが動いていれば、ポートがぶつかって管理画面が開かない。SSH もホストの 22 番とぶつかる。こうしたポートは環境変数で変えられる。

## `compose.yaml` に環境変数を足す

[「MikoPBX の導入」](../intro/install.md)の `compose.yaml` の `environment:` に、変えたいポートを足す。

```yaml
# compose.yaml（environment の部分）
    environment:
      - ID_WWW_USER=${ID_WWW_USER}
      - ID_WWW_GROUP=${ID_WWW_GROUP}
      - PBX_NAME=acme-pbx
      - PBX_TIMEZONE=Asia/Tokyo
      - SSH_PORT=2222
      - WEB_PORT=8080
      - WEB_HTTPS_PORT=8443
```

| 環境変数 | 対象 | 既定 |
|---|---|---|
| `WEB_PORT` | 管理画面と API（HTTP） | 80 |
| `WEB_HTTPS_PORT` | 管理画面と API（HTTPS） | 443 |
| `SSH_PORT` | SSH | 22 |
| `SIP_PORT` | SIP | 5060 |
| `TLS_PORT` | SIP の TLS | 5061 |
| `RTP_PORT_FROM`、`RTP_PORT_TO` | RTP の範囲 | 10000、10800 |
| `AMI_PORT` | AMI | 5038 |
| `AJAM_PORT`、`AJAM_PORT_TLS` | AJAM と ARI | 8088、8089 |

## 作り直して、もう一度再起動する

環境変数を変えたら、コンテナを作り直す。

```console
$ ID_WWW_USER="$(id -u www-user)" ID_WWW_GROUP="$(id -g www-user)" docker compose up -d
 Container mikopbx Recreated 
 Container mikopbx Starting 
 Container mikopbx Started 
```

**この時点ではポートはまだ変わっていない。** 環境変数の値は起動の途中で設定のデータベースに書き込まれるが、その起動では古い値のままサービスが立ち上がる。起動が終わるのを待って、一度再起動する。

```console
$ docker compose restart
 Container mikopbx Restarting 
 Container mikopbx Started 
```

再起動のあとで待ち受けているポートを確かめると、新しい番号になっている。

```console
$ docker exec mikopbx sh -c "ss -ltn | grep -E ':(80|443|8080|8443|2222) '"
LISTEN 0      511          0.0.0.0:8443      0.0.0.0:*   
LISTEN 0      1000         0.0.0.0:2222      0.0.0.0:*   
LISTEN 0      511          0.0.0.0:8080      0.0.0.0:*   
LISTEN 0      1000            [::]:2222         [::]:*   
```

80 番と 443 番は使われなくなり、管理画面は `http://<ホストのアドレス>:8080` で開く。

## 画面から変える

同じポートは「一般設定」の「SIP」「AMI&ARI」「SSH」「HTTP/HTTPS」のタブでも変えられる。画面で変えた値も、環境変数で渡した値も、行き先は同じ設定のデータベースである。

ただし、環境変数を `compose.yaml` に残しているかぎり、起動のたびにその値がデータベースに書き戻される。画面で 8080 番を 9090 番に変えると、その場では 9090 番に変わる。しかし次の起動でデータベースの値が 8080 番に戻され、そのまた次の起動で、待ち受けるポートも 8080 番に戻る。環境変数で渡したポートは、`compose.yaml` のほうを直して変える。

## SIP のポートを変えるとき

SIP のポートを 5060 番から変えると、総当たりの試行は減るが、電話機とプロバイダーの設定もすべて合わせる必要がある。プロバイダーが 5060 番でしか受け付けない契約もある。守りはポートの変更に頼らず、ファイアウォールとハッキング保護で固める（[「ネットワークとファイアウォール」](../network/README.md)）。
