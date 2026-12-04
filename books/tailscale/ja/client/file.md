# `tailscale file`: ファイルを送る

メモ一枚を別の端末に渡すためだけに、クラウドのストレージや USB メモリを使うのは大げさである。`tailscale file` は、同じ tailnet のノードに、直接ファイルを送る（Taildrop）。

## `tailscale file cp`: 送る

宛先はノードの名前に `:` を付けた形で書く。`laptop` から `server` に `memo.txt` を送る。

```console
$ echo "明日の会議は 10 時から" > memo.txt
$ tailscale file cp memo.txt server:
```

送れる相手は `tailscale file cp --targets` で一覧できる。

```console
$ tailscale file cp --targets
100.64.0.2	server
```

## `tailscale file get`: 受け取る

送られたファイルは、受け取る側の `tailscaled` が持つ受信箱に置かれる。受信箱から好きなディレクトリへ移すのが `tailscale file get` である。

```console
$ mkdir -p inbox
$ tailscale file get inbox
$ cat inbox/memo.txt
明日の会議は 10 時から
```

`--wait` を付けると、受信箱が空のときはファイルが届くまで待つ。`--loop` は、届くたびに受け取り続ける。同じ名前のファイルが移動先にあるときの動作は `--conflict`（`skip`、`overwrite`、`rename`）で決める。既定は `skip` で、既存のファイルを残し、受信箱のファイルもそのままにして、エラーを出す。

**受信箱のファイルは `tailscale file get` で移すまで `tailscaled` の状態ディレクトリにある。** 受け取るつもりのないファイルが溜まっていないかは、ときどき確かめるとよい。

headscale で Taildrop を使うには、設定ファイルの `taildrop.enabled`（既定は有効）が必要である。
