# DERP: 中継サーバー

直接の経路を作れないノードどうしは、DERP サーバーが通信を中継する（[「`tailscale ping`: 通信の経路を確かめる」](../basics/ping.md)）。headscale は、既定では、Tailscale 社が無償で公開している DERP サーバーを、クライアントに案内する。自前の DERP が要るのは、外部のサーバーに頼りたくないとき、特定の地域の遅延を減らしたいときである。

## 既定の動き

設定の `derp.urls` は、取得する DERP マップの URL で、既定は `https://controlplane.tailscale.com/derpmap/default` である。headscale は、これを `derp.update_frequency`（既定は 3 時間）ごとに取り直す。`tailscale netcheck` の `DERP latency` に並ぶ地域は、このマップが配ったものである。

## 内蔵の DERP サーバーを有効にする

headscale には、DERP サーバーが内蔵されている。既定は無効で、`derp.server.enabled` を `true` にして、headscale のサーバーの公開 IP アドレスを書く。

```yaml
derp:
  server:
    enabled: true
    ipv4: 198.51.100.1
    ipv6: 2001:db8::1
```

内蔵の DERP は HTTPS（tcp/443）と STUN（udp/3478）を使うので、ポートを開ける必要がある（[「`headscale` の導入」](install.md)）。ドキュメントによると、内蔵の DERP は Tailscale が公開する DERP の一覧に追加される。

## Tailscale の DERP を使わない

自前の DERP だけを使うときは、`derp.urls` を空にする。

```yaml
derp:
  server:
    enabled: true
    ipv4: 198.51.100.1
    ipv6: 2001:db8::1
  urls: []
```

**`derp.urls` を空にすると、DERP サーバーが headscale の一台だけになり、それが単一の故障点になる。** 外す前に、内蔵の DERP に、ノードが接続できることを確かめる。`tailscale debug derp <地域コード>` で、ノードから DERP への接続を試せる。

## DERP マップを調整する

DERP マップは、YAML のファイル（`derp.paths`）で調整できる。特定の地域を外したり、自前のサーバーを地域として足したりする。リポジトリの `derp-example.yaml` が、書き方の例である。

```yaml
regions:
  1: null
```

これは、地域 ID が `1` の DERP を、配る一覧から外す指定である。

この節の設定は、HTTPS で公開した headscale が前提なので、本書の環境（HTTP の `hs` コンテナ）では動かしていない。内容は headscale のドキュメントにもとづく。
