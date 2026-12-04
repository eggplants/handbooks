# `tailscale status` / `tailscale ip`: 仲間と IP アドレスを調べる

「あのサーバーの IP アドレスは何だったか」と思ったら、`tailscale status` を見る。参加しているノードが一覧で出る。

```console
$ tailscale status
100.64.0.1  laptop  alice  linux  -                                   
100.64.0.2  server  alice  linux  active; direct 198.51.100.20:41412  
```

列は左から、IP アドレス、名前、所有者、OS、状態である。状態の `-` は、そのノードがオンラインで、まだ通信していないことを表す。通信したことがあって今は止まっていれば `idle`、オフラインなら `offline` と最後に見えた時刻が出る。いま通信しているノードは `active` で始まり、直接つながっていれば `direct` と相手のアドレス、DERP を経由していれば `relay` と DERP の名前が続く。通信したバイト数は最後に `tx` と `rx` で出る。

## 一覧を絞る

`--active` は、通信中のノードだけを出す。`--self=false` と `--peers=false` は、それぞれ自分自身、ほかのノードを一覧から外す。

```console
$ tailscale status --active
100.64.0.1  laptop  alice  linux  -                                   
100.64.0.2  server  alice  linux  active; direct 198.51.100.20:41412  
```

## 機械で読む

スクリプトから使うときは、`--json` で全体を JSON にする。フィールドの定義はバージョンごとにリポジトリの `ipn/ipnstate/ipnstate.go` にある。形式は将来変わる可能性があるので、ヘルプにも注意が書かれている。使い方の例は[「`tailscale status --json` を `jq` で読む」](../recipes/jq.md)にある。

## `tailscale ip`: 自分や相手の IP アドレスを出す

`tailscale ip` は、IP アドレスだけを出す。引数がなければ自分、ノードの名前や IP アドレスを渡せばそのノードのものである。

```console
$ tailscale ip
100.64.0.1
fd7a:115c:a1e0::1
$ tailscale ip -4 server
100.64.0.2
```

`-4` は IPv4、`-6` は IPv6 だけを出す。`-1` は、どちらか一つだけを出す。シェルの変数に入れて、別のコマンドに渡すときに使う。

```console
$ curl -s -m 5 http://$(tailscale ip -4 server):80/ ; echo "終了コード: $?"
終了コード: 7
```

この例では、`server` が 80 番を開けていないので、`curl` は失敗している。ノードに届くことと、そのノードのポートが開いていることは別の話である。
