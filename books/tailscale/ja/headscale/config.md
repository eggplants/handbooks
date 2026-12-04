# `config.yaml`: 設定ファイル

headscale の設定は、一つの YAML ファイルにまとまっている。パッケージで入れたときの場所は `/etc/headscale/config.yaml` で、`-c` か環境変数の `HEADSCALE_CONFIG` で別の場所を指せる。ファイルの雛形は、リポジトリの `config-example.yaml` にある。使っているバージョンと同じタグのものを使う。

**設定の変更は headscale を再起動しないと反映されない。** 例外はポリシーのファイルで、SIGHUP を送れば読み直される（[「ポリシーが tailnet を決める」](../acl/README.md)）。

## 本書の環境の設定

次は本書の実行例で動かしている設定から、コメントと空行を除いたものの一部である。

```console
$ grep -v -e '^\s*#' -e '^\s*$' /etc/headscale/config.yaml | head -42
---
server_url: http://hs:8080
listen_addr: 0.0.0.0:8080
metrics_listen_addr: 0.0.0.0:9090
grpc_listen_addr: 127.0.0.1:50443
grpc_allow_insecure: false
trusted_proxies: []
noise:
  private_key_path: /var/lib/headscale/noise_private.key
prefixes:
  v4: 100.64.0.0/10
  v6: fd7a:115c:a1e0::/48
  allocation: sequential
derp:
  server:
    enabled: false
    region_id: 999
    region_code: "headscale"
    region_name: "Headscale Embedded DERP"
    verify_clients: true
    stun_listen_addr: "0.0.0.0:3478"
    private_key_path: /var/lib/headscale/derp_server_private.key
    automatically_add_embedded_derp_region: true
    ipv4: 198.51.100.1
    ipv6: 2001:db8::1
  urls:
    - https://controlplane.tailscale.com/derpmap/default
  paths: []
  auto_update_enabled: true
  update_frequency: 3h
disable_check_updates: true
node:
  expiry: 0
  ephemeral:
    inactivity_timeout: 30m
  routes:
    ha:
      probe_interval: 10s
      probe_timeout: 5s
database:
  type: sqlite
  debug: false
```

本書の環境ではほかのコンテナから届くように、`listen_addr` と `metrics_listen_addr` を `0.0.0.0` にしている。`server_url` は、クライアントに伝える headscale のアドレスで、`listen_addr` は、headscale が実際に待ち受けるアドレスである。リバースプロキシの後ろに置くなら、二つは別の値になる。

設定を書き換えたら、`headscale configtest` で検査する。

```console
$ headscale configtest
2026-12-04T13:34:43Z INF Opening database database=sqlite3 path=/var/lib/headscale/db.sqlite
```

**`server_url` が HTTP で、443 番以外のときは、headscale を再起動すると、参加済みのノードが戻らないことがある。** 本書の環境（`http://hs:8080`）では、再起動のあと、ノードが一分以上たってもオフラインのままだった。ノードのログに `controlhttp: forcing port 443 dial due to recent noise dial` と出て、443 番の HTTPS へ接続しようとしていた。headscale のドキュメントが、本番では HTTPS の 443 番を勧めているのは、このためと考えられる。本書の実行例では、再起動が要らないように設定を組んだ。

## 主な設定

| キー | 内容 |
|---|---|
| `server_url` | クライアントが接続するアドレス。443 番以外では、クライアントが戸惑う場面がある |
| `listen_addr` | 待ち受けるアドレスとポート |
| `metrics_listen_addr` | メトリクスとデバッグの待ち受け。外に公開しない。`null` で無効になる |
| `grpc_listen_addr` | gRPC の待ち受け |
| `noise.private_key_path` | クライアントとの通信に使う秘密鍵 |
| `prefixes.v4` / `prefixes.v6` | ノードに割り当てる IP アドレスの範囲。既定は `100.64.0.0/10` と `fd7a:115c:a1e0::/48` |
| `prefixes.allocation` | アドレスの割り当て方。`sequential`（前に割り当てた次のアドレスから）か `random` |
| `derp.server.enabled` | 内蔵の DERP サーバーの有効化。既定は無効（[「DERP: 中継サーバー」](derp.md)） |
| `derp.urls` | 取得する DERP マップの URL。既定は Tailscale の公開のもの |
| `node.expiry` | ノードの認証の有効期間。`0` で無期限 |
| `node.ephemeral.inactivity_timeout` | 一時的なノードを、接続が途絶えてから削除するまでの時間 |
| `database.type` | `sqlite` か `postgres` |
| `tls_cert_path` / `tls_key_path` | 自分で用意した証明書で TLS にする |
| `tls_letsencrypt_hostname` | Let's Encrypt で証明書を自動取得する |
| `log.level` | `panic` から `trace` まで。既定は `info` |
| `policy.mode` | ポリシーの置き場所。`file` か `database` |
| `policy.path` | ポリシーのファイル |
| `dns.*` | MagicDNS と名前解決（[「DNS の設定」](dns.md)） |
| `unix_socket` | `headscale` コマンドが接続するソケット |
| `logtail.enabled` | クライアントのログを Tailscale 社に送らせる。既定は無効 |
| `taildrop.enabled` | Taildrop の有効化。既定は有効 |

## `headscale` コマンドの接続先

`headscale users list` のような管理のコマンドは、`unix_socket` に、`headscale serve` が作るソケットで接続する。このソケットのパーミッションは `unix_socket_permission`（既定は `0770`）で決まる。管理のコマンドを実行するユーザーが、そのグループに属している必要がある。
