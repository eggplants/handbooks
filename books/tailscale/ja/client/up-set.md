# `tailscale up` / `tailscale set`: 設定を変える

ノードの設定は `--hostname` でノードの名前を決める、`--accept-routes` で他のノードが広告した経路を受け入れる、というように、いくつもある。設定を変えるコマンドは `tailscale up`、`tailscale set`、`tailscale get` の三つあり、考え方が違う（`get` は値を見るだけである）。

## `tailscale up`: 全部を指定し直す

`tailscale up` に設定のフラグを渡すときは、**変えたい設定だけでなく、すでに既定と違う値にしているすべての設定を、そのとき指定する必要がある。** 一つでも抜けると、コマンドは何も変えずに終わり、抜けている設定を並べた形を教える。

```console
$ tailscale up --hostname=laptop2
Error: changing settings via 'tailscale up' requires mentioning all
non-default flags. To proceed, either re-run your command with --reset or
use the command below to explicitly mention the current value of
all non-default settings:

	tailscale up --hostname=laptop2 --login-server=http://hs:8080
```

案内された形で実行し直すと、通る。ただし、`--login-server` のように、すでに設定した値を毎回書くことになる。`--reset` を付けると、指定のない設定が既定値に戻る。

## `tailscale set`: 指定した設定だけを変える

`tailscale set` は、指定したフラグだけを変える。`up` と違って、既定値を持たず、ほかの設定は触らない。

```console
$ tailscale set --hostname=laptop2
$ tailscale status
100.64.0.1  laptop2  alice  linux  -                                   
100.64.0.2  server   alice  linux  active; direct 198.51.100.20:37694  
```

ノードの名前は、コントロールサーバー側にも反映される。`headscale nodes list` の `Hostname` の列が `laptop2` に変わる。

## `tailscale get`: いまの値を見る

`tailscale get <設定名>` が一つの値を、`tailscale get all` がすべての値を出す。

```console
$ tailscale get hostname
laptop2
$ tailscale get all
NAME                           VALUE
accept-dns                     true
accept-routes                  false
advertise-connector            false
advertise-exit-node            false
advertise-routes               
auto-update                    false
exit-node                      
exit-node-allow-lan-access     false
hostname                       laptop2
netfilter-mode                 on
nickname                       
operator                       
relay-server-port              
relay-server-static-endpoints  
report-posture                 false
shields-up                     false
snat-subnet-routes             true
ssh                            false
stateful-filtering             false
update-check                   true
webclient                      false
```

## 主な設定

| 設定 | 内容 |
|---|---|
| `--hostname` | ノードの名前。既定は OS のホスト名 |
| `--accept-dns` | コントロールサーバーが配る DNS の設定を使う（既定は有効）。[「MagicDNS: 名前で呼ぶ」](dns.md) |
| `--accept-routes` | ほかのノードが広告した経路を使う。[「サブネットルーター: LAN をつなぐ」](subnet.md) |
| `--advertise-routes` | このノードがつなぐ LAN の経路を広告する |
| `--advertise-exit-node` | このノードを exit node として申し出る。[「exit node: 通信をまとめて中継する」](exit-node.md) |
| `--exit-node` | 通信をまとめて中継させるノード |
| `--ssh` | Tailscale SSH のサーバーを動かす。[「`tailscale ssh`: 鍵なしで SSH する」](ssh.md) |
| `--shields-up` | ほかのノードからの接続をすべて拒む |
| `--operator` | `sudo` なしで操作できる Unix ユーザー |

`up` だけが受け付けるフラグ（`--login-server`、`--auth-key`、`--force-reauth` など）は、ログインに関わる設定である。全体の一覧は[「`tailscale` コマンド一覧」](../appendix/cli.md)にある。
