# `tailscale status --json` を `jq` で読む

`tailscale status` の表は、人が読むためのもので、列を切り出して使うのは壊れやすい。スクリプトからノードの情報を使うなら、`tailscale status --json` を、`jq` で読む。

**`--json` の形式は、バージョンによって変わることがある。** ヘルプにも、その旨の警告がある。使うフィールドは、使っているバージョンの `ipn/ipnstate/ipnstate.go` で確かめる。

## 自分の状態を調べる

`BackendState` は、`tailscaled` の状態を表す。`Running` なら tailnet につながっている。

```console
$ tailscale status --json | jq -r .BackendState
Running
$ tailscale status --json | jq -r '.Self | [.HostName, (.TailscaleIPs | join(" "))] | @tsv'
laptop	100.64.0.1 fd7a:115c:a1e0::1
```

## ほかのノードを一覧する

`Peer` は、ノードの鍵をキーにしたオブジェクトである。`.[]` で、値を取り出す。

```console
$ tailscale status --json | jq -r '.Peer[] | [.HostName, .TailscaleIPs[0], .OS, (.Online | tostring)] | @tsv'
server	100.64.0.2	linux	true
```

## 条件で絞る

オンラインで、直接つながっているノードだけを出す。

```console
$ tailscale status --json | jq -r '.Peer[] | select(.Online and .CurAddr != "") | .HostName'
server
```

`CurAddr` は、直接の経路のアドレスで、DERP を経由しているときは空になる。

## 警告を調べる

`Health` は、`tailscale status` が `# Health check:` として出す警告の配列である。空なら、警告はない。

```console
$ tailscale status --json | jq '.Health'
[]
```

監視のスクリプトでは、`BackendState` が `Running` でないとき、`Health` が空でないときを、異常として扱うとよい。
