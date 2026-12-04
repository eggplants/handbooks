# exit node: 通信をまとめて中継する

喫茶店の公衆 Wi-Fi から、自宅や会社のネットワーク経由でインターネットに出たい。tailnet の中のあるノードを exit node にすると、ほかのノードは、tailnet の外への通信をすべて、そのノードに任せられる。

![exit node を使うノードは、インターネット宛ての通信をすべて exit node に送り、exit node が代わりにインターネットへ出る](../images/exit-node.svg)

仕組みはサブネットルーターと同じで、広告する経路が `0.0.0.0/0`（と IPv6 の `::/0`）、つまり「すべての宛先」になるだけである。IP フォワーディングの設定と、経路の承認も同じように要る。

## exit node になるノードの設定

```console
$ tailscale set --advertise-exit-node
$ headscale nodes list-routes
ID | Hostname | Approved | Available | Serving (Primary)
2  | server   |          | 0.0.0.0/0 |                  
   |          |          | ::/0      |                  
$ headscale nodes approve-routes --identifier 2 --routes 0.0.0.0/0,::/0
Node updated
```

IPv4 と IPv6 のどちらか一方を承認すれば、もう一方も自動で承認される。

## exit node を使う

使うノードで、まず選べる exit node を一覧する。

```console
$ tailscale exit-node list

 IP             HOSTNAME               COUNTRY     CITY      STATUS     
 100.64.0.2     server.example.com     -           -         -          

# To view the complete list of exit nodes for a country, use `tailscale exit-node list --filter=` followed by the country name.
# To use an exit node, use `tailscale set --exit-node=` followed by the IP or hostname.
# To have Tailscale suggest an exit node, use `tailscale exit-node suggest`.
```

`tailscale set --exit-node` に、ノードの名前か IP アドレスを渡すと、通信が切り替わる。切り替えの前後で、`1.1.1.1` への経路を比べる。

```console
$ ip route get 1.1.1.1
1.1.1.1 via 198.51.100.1 dev eth0 src 198.51.100.10 uid 0 
    cache 
$ tailscale set --exit-node=server
$ ip route get 1.1.1.1
1.1.1.1 dev tailscale0 table 52 src 100.64.0.1 uid 0 
    cache 
$ curl -s -o /dev/null -w "%{http_code}\n" http://1.1.1.1/
301
$ tailscale status
100.64.0.1  laptop  alice  linux  -                                                             
100.64.0.2  server  alice  linux  active; exit node; direct 198.51.100.20:60071, tx 868 rx 972  
```

はじめは Docker のゲートウェイ（`198.51.100.1`）に向かっていた経路が、切り替えのあとは `tailscale0` に入る。`tailscale status` には、`exit node` と出る。やめるときは、値を空にする。

```console
$ tailscale set --exit-node=
$ ip route get 1.1.1.1
1.1.1.1 via 198.51.100.1 dev eth0 src 198.51.100.10 uid 0 
    cache 
```

## 経路の外にある LAN には届かない

**exit node は、自分がつながっている LAN への通信を中継しない。** exit node 越しに、インターネットだけを使わせる「ゲスト用の Wi-Fi」のような振る舞いである。`server` がつながる `192.168.1.0/24` の `nas` には、exit node を使っても届かない。

```console
$ tailscale set --exit-node=server
$ curl -s -m 3 http://192.168.1.20/ ; echo "終了コード: $?"
終了コード: 28
$ tailscale set --exit-node=
```

LAN にも届かせたいときは、exit node とは別に、LAN の範囲をサブネットルートとして広告する（[「サブネットルーター: LAN をつなぐ」](subnet.md)）。

## exit node を使うノード側の LAN

逆に、exit node を使っているノード自身の LAN（プリンターなど）に、そのノードから届かなくなることがある。LAN への直接の通信を残すには、`--exit-node-allow-lan-access` を使う。

誰が exit node を使えるかは、ポリシーの `autogroup:internet` で決める（[「grants: 通信を許可する」](../acl/grants.md)）。
