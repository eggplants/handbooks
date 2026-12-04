# `tailscaled` と `tailscale` の関係

`tailscale up` を実行しても、tailnet に入る作業をしているのは、そのコマンドではない。`tailscale` は、常駐している `tailscaled` に頼みごとを伝えるだけの窓口で、WireGuard の暗号化、NAT 越え、仮想インターフェースと経路の設定、DNS の設定は、すべて `tailscaled` が行う。

![tailscale コマンドは Unix ドメインソケットを通して tailscaled に頼み、tailscaled がコントロールサーバーと相手の端末に接続する](../images/daemon-cli.svg)

二つは Unix ドメインソケットでつながる。Linux の既定の場所は `/var/run/tailscale/tailscaled.sock` で、`--socket` で変えられる。`tailscaled` の状態（ログインの結果、鍵、受け取ったファイル）は、systemd のサービスなら `/var/lib/tailscale` に置かれる。次は本書の実行例で使っている `laptop` の中身である。

```console
$ ls -l /var/run/tailscale/tailscaled.sock
srw-rw-rw- 1 root root 0 Dec  4 13:32 /var/run/tailscale/tailscaled.sock
$ ls /var/lib/tailscale
derpmap.cached.json
dns-cache
files
profile-data
tailscaled.log.conf
tailscaled.state
```

`tailscaled.state` がログインの結果を持っているので、`tailscaled` を再起動してもログインし直す必要はない。`tailscaled` が止まっていると、`tailscale` は何もできず、つながる先がないことを伝えて終わる。

## つなぐのをやめる

tailnet から一時的に離れるなら、`tailscale down` を使う。ログインの結果は残るので、`tailscale up` で戻れる。

```console
$ tailscale down
$ tailscale status
Tailscale is stopped.
$ tailscale up
$ tailscale status
100.64.0.1  laptop  alice  linux  -                    
100.64.0.2  server  alice  linux  idle, tx 796 rx 860  
```

`tailscale down` は、接続をやめるだけで、コントロールサーバーの側のノードを消さない。ノードを手放すときは `tailscale logout` を使う（[「ログインの方法」](login.md)）。

## root 以外のユーザーが操作する

ソケットは、既定では root が所有している。`sudo` を付けずに `tailscale` を使いたいユーザーは、`tailscale set --operator=<ユーザー名>` で登録できる。
