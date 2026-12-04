# サブネットルーター: LAN をつなぐ

家の中の NAS、プリンター、ネットワークカメラのように、`tailscaled` を入れられない機器がある。その機器と同じ LAN にいるノードを一台、サブネットルーターにすると、ほかのノードが LAN の機器に、そのノードを通して届く。

![tailnet のノードは、サブネットルーターを経由して LAN の機器に届く](../images/subnet-router.svg)

本書の環境では、`server` が `192.168.1.0/24` の LAN につながっていて、その LAN に `nas`（`192.168.1.20`）が置かれている。`laptop` は LAN の外にいるので、`nas` に届かない。

```console
$ curl -s -m 3 http://192.168.1.20/ ; echo "終了コード: $?"
終了コード: 28
```

## ルーターになるノードで経路を広告する

`server` で、`--advertise-routes` に LAN の範囲を渡す。

```console
$ tailscale set --advertise-routes=192.168.1.0/24
$ tailscale status
100.64.0.2  server  alice  linux  -  
100.64.0.1  laptop  alice  linux  -  

# Health check:
#     - Subnet routing is enabled, but IP forwarding is disabled. Check that IP forwarding is enabled on your machine.
```

出力の末尾にある警告は、このノードが経路を広告しているのに、IP フォワーディング（受け取った通信を別のネットワークに渡す OS の機能）が無効なことを伝えている。**IP フォワーディングを有効にしないと、広告も承認も済んでいても、LAN には届かない。** Linux では `sysctl` で有効にする。

```console
$ sysctl -w net.ipv4.ip_forward=1 net.ipv6.conf.all.forwarding=1
net.ipv4.ip_forward = 1
net.ipv6.conf.all.forwarding = 1
```

再起動のあとも有効にしたいときは、同じ設定を `/etc/sysctl.d/` の下のファイルに書く。

## コントロールサーバーで経路を承認する

広告しただけでは使われない。広告した経路を使ってよいか、headscale の管理者が承認する。

```console
$ headscale nodes list-routes
ID | Hostname | Approved | Available      | Serving (Primary)
2  | server   |          | 192.168.1.0/24 |                  
$ headscale nodes approve-routes --identifier 2 --routes 192.168.1.0/24
Node updated
$ headscale nodes list-routes
ID | Hostname | Approved       | Available      | Serving (Primary)
2  | server   | 192.168.1.0/24 | 192.168.1.0/24 | 192.168.1.0/24   
```

`Available` が広告された経路、`Approved` が承認された経路、`Serving (Primary)` が、いま実際に使われている経路である。経路を自動で承認するには、ポリシーの `autoApprovers` を使う（[「`autoApprovers`: ルートを自動で承認する」](../acl/auto-approvers.md)）。

## 使う側のノードで経路を受け入れる

経路を使うノードは `--accept-routes` を有効にする。Linux のクライアントでは、既定が無効である。

```console
$ tailscale set --accept-routes
$ curl -s -m 3 http://192.168.1.20/
hello from nas
$ ip route get 192.168.1.20
192.168.1.20 dev tailscale0 table 52 src 100.64.0.1 uid 0 
    cache 
$ cat /tmp/access.log
192.168.1.10 - - [04/Dec/2026 13:33:59] "GET / HTTP/1.1" 200 -
```

`laptop` から `nas` に届いた。`ip route get` が示すとおり、`192.168.1.20` への通信は、`tailscale0` というインターフェースに入り、`server` に届けられている。`nas` のアクセスログを見ると、接続元は `laptop` ではなく、`server` の LAN 側のアドレス（`192.168.1.10`）になっている。`--snat-subnet-routes` が既定で有効なためで、機器側に、tailnet への戻りの経路を設定する必要はない。
