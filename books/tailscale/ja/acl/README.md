# ポリシーが tailnet を決める

tailnet に参加したノードは、既定ではすべて互いに通信できる。ノードが増えると、「開発用のラップトップが本番のデータベースに届く」ことが、困りごとになる。誰がどのノードのどのポートに届くかは、ポリシーというファイルで決める。

![ポリシーは、送る側と受ける側とポートの組を一行ずつ許可し、書かれていない通信は通さない](../images/policy-rules.svg)

ポリシーは、コントロールサーバーが読み、各ノードに、そのノードが受け付けてよい通信の一覧として配る。通信を止めるのは、受け取るノードの `tailscaled` である。

## `headscale` でのポリシーファイル

headscale は、Tailscale と同じ HuJSON（コメントと末尾のカンマを書ける JSON）でポリシーを書く。ファイルの場所は、設定の `policy.path` で指定する。ポリシーを変えたら、headscale を再読み込みして反映する。systemd のサービスなら `systemctl reload headscale`、プロセスに直接送るなら SIGHUP である。

```console
$ kill -HUP $(pidof headscale)
```

ファイルを書いたら、適用する前に `headscale policy check` で文法を確かめられる。

```console
$ headscale policy check --file /var/lib/headscale/policy.hujson
Policy is valid
$ headscale policy get
{}
```

**ポリシーを読み込んでいなければ、すべての通信を許す。** ファイルを `{}` にした場合も、通信は制限されない。通信を絞るには、`grants`（または古い書き方の `acls`）を書く。全部を止めるには、空の `grants` を書く。

```json
{
  "grants": []
}
```

```console
$ tailscale status
100.64.0.1  laptop  alice  linux  -  
$ tailscale ping -c 2 server
error looking up IP of "server": lookup server on 100.100.100.100:53: no such host
```

どのノードにも届かなくなる。**`grants` を空にすると、ノードは互いの一覧からも消える。** この状態からポリシーを足して、許す通信を一つずつ増やしていく。

この章では通信を許す `grants`、サーバーに役割を持たせるタグ、SSH のルール、経路の自動承認を扱う。headscale が対応していない機能（端末の状態を条件にする `postures` など）は、`headscale` のドキュメントの Limitations にまとまっている。
