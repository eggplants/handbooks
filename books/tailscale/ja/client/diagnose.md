# 困ったときの調べ方

つながらないとき、原因はノードの状態、経路、ポリシー、相手のサービスのどこにでもありうる。外側から順に切り分ける。

## `tailscale status` の警告を読む

`tailscale status` は、ノードに問題があれば、一覧のあとに `# Health check:` として原因を出す。IP フォワーディングが無効なことは、その例である（[「サブネットルーター: LAN をつなぐ」](subnet.md)）。まず、ここに何も出ていないことを確かめる。

## 経路を確かめる

相手のノードに届くかは `tailscale ping` で確かめる（[「`tailscale ping`: 通信の経路を確かめる」](../basics/ping.md)）。応答がなければ、ポリシーが通信を許していないか、相手が止まっている。応答があって、OS の `ping` が通らなければ、相手のファイアウォールが原因である。

直接の通信ができないときは、DERP の中継に切り替わる。次の例は `server` の UDP をすべて落として、直接の経路を作れなくしたものである。

```console
$ iptables -I INPUT -p udp -j DROP
$ tailscale ping -c 4 server
ping "100.64.0.2" timed out
ping "100.64.0.2" timed out
pong from server (100.64.0.2) via DERP(tok) in 17ms
pong from server (100.64.0.2) via DERP(tok) in 17ms
direct connection not established
$ tailscale status
100.64.0.1  laptop  alice  linux  -                    
100.64.0.2  server  alice  linux  active; relay "tok"  
```

はじめの数回は応答がなく、そのあと `via DERP(tok)` の応答が返る。`tailscale status` も、直接の経路を表す `direct` ではなく、`relay "tok"` を出す。DERP 経由でも通信はできるが、遅延は大きくなる。直接の経路を作れないときは、ネットワークが UDP を通しているか、双方が NAT を越えられるかを調べる。

## ネットワークの状態を調べる

`tailscale netcheck` が、UDP が使えるか、外向きの IP アドレスが宛先で変わるか、近い DERP がどこかを教える（[「`tailscale ping`: 通信の経路を確かめる」](../basics/ping.md)）。

## 数値を見る

`tailscale metrics print` は、`tailscaled` が持つ指標（広告した経路の数、警告の数、通信量など）を、Prometheus の形式で出す。

```console
$ iptables -F
$ tailscale metrics print | head -8
# TYPE tailscaled_advertised_routes gauge
# HELP tailscaled_advertised_routes Number of advertised network routes (e.g. by a subnet router)
tailscaled_advertised_routes 0
# TYPE tailscaled_approved_routes gauge
# HELP tailscaled_approved_routes Number of approved network routes (e.g. by a subnet router)
tailscaled_approved_routes 0
# TYPE tailscaled_health_messages gauge
# HELP tailscaled_health_messages Number of health messages broken down by type.
```

## サポートに報告する

`tailscale bugreport` は、報告のための識別子を出す。ログの送信を止めている `tailscaled` では、サポートを受けられないことを示す識別子になる。

```console
$ tailscale bugreport
BUG-NO-LOGS-NO-SUPPORT-this-node-has-had-its-logging-disabled
```

headscale の設定の `logtail.enabled` は、既定で無効である。有効にすると、クライアントのログが Tailscale 社に送られる。
