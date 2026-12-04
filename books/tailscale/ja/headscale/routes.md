# ルートの承認

サブネットルーターと exit node は、ノードが経路を広告しただけでは、使われない。headscale の管理者が、広告された経路を承認して、初めて有効になる。ノードを動かす手順は、[「サブネットルーター: LAN をつなぐ」](../client/subnet.md)と[「exit node: 通信をまとめて中継する」](../client/exit-node.md)で説明した。この節は、管理者の側の操作を詳しく述べる。

## 広告された経路と承認された経路

`headscale nodes list-routes` は、ノードごとに、広告された経路（`Available`）、承認された経路（`Approved`）、実際に使われている経路（`Serving (Primary)`）を出す。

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

## 承認の置き換え

`headscale nodes approve-routes` は、渡した経路のリストで、承認済みの経路を置き換える。足すのではない。経路を一つ追加したいときは、すでに承認した経路もすべて書く。承認を全部外すときは、空の文字列を渡す。

```console
$ ip route get 192.168.1.20
192.168.1.20 dev tailscale0 table 52 src 100.64.0.1 uid 0 
    cache 
$ headscale nodes approve-routes --identifier 2 --routes ""
Node updated
$ headscale nodes list-routes
ID | Hostname | Approved | Available      | Serving (Primary)
2  | server   |          | 192.168.1.0/24 |                  
$ ip route get 192.168.1.20
192.168.1.20 via 198.51.100.1 dev eth0 src 198.51.100.10 uid 0 
    cache 
```

承認を外すと、広告は残っていても、使うノードの経路表から、その経路が消える。

## 同じ経路を複数のノードが広告する

二台のサブネットルーターが同じ経路を広告すると、headscale は、一台を主に選び、その一台が止まったら、もう一台に切り替える。この冗長化は設定の `node.routes.ha` で、死活の確認の間隔（`probe_interval`、既定は 10 秒）と、応答を待つ時間（`probe_timeout`、既定は 5 秒）を決める。二台以上のノードが同じ経路を広告すると、自動で有効になる。

## ポリシーで制限する

経路を使えるノードはポリシーで絞れる。exit node を使えるのは、`autogroup:internet` を `dst` にする grants で許されたノードに限る（[「grants: 通信を許可する」](../acl/grants.md)）。承認を自動化するときは、`autoApprovers` を使う（[「`autoApprovers`: ルートを自動で承認する」](../acl/auto-approvers.md)）。
