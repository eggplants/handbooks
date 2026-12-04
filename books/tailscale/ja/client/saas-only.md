# `headscale` では動かない機能

Tailscale には、コントロールサーバーが特別な機能を提供して初めて動くコマンドがある。headscale は互換の実装だが、すべてを持っているわけではない。本書の実行例の環境では、次のコマンドが動かなかった。動かないことと、その表示を示す。

## `tailscale funnel`: インターネットへの公開

`tailscale serve` が tailnet の中だけに公開するのに対し、`tailscale funnel` は、サービスをインターネットに公開する。HTTPS の証明書とコントロールサーバー側の対応が要るので、headscale では使えない。

```console
$ tailscale funnel 8080
Funnel not available; HTTPS must be enabled. See https://tailscale.com/s/https.
```

## `tailscale cert`: TLS 証明書

`tailscale cert` は、ノードの名前に対する TLS 証明書を取る。証明書の発行はコントロールサーバーの機能であり、headscale は対応していない。

```console
$ tailscale cert server.example.com
500 Internal Server Error: your Tailscale account does not support getting TLS certs
```

証明書が要るときは、別の仕組み（自前の認証局、ACME のクライアントなど）で用意する。

## `tailscale lock`: tailnet lock

tailnet lock は新しいノードの参加に、既存のノードの署名を要求する機能である。headscale には、この機能がない。`tailscale lock status` は、「有効ではない」と答える。

```console
$ tailscale lock status
Tailnet Lock is NOT enabled.

This node's tailnet-lock key: tlpub:90c8cd661a40bd76fbce5fe3a0f182dbe0bdc7a8452f4be3cad1fcb5a92a6e10
```

## `tailscale drive`: Taildrive

Taildrive はディレクトリを tailnet に共有する機能である。ポリシーの `nodeAttrs` に `drive:share` と `drive:access` を書くと、共有の設定までは通るが、本書の環境では、別のノードからのアクセスが `taildrive not permitted` で拒まれた。アクセスを許すための grants の書き方は、動かして確かめていない。

## 表示がちがうだけの機能

SaaS との違いが、動作ではなく表示にある機能もある。ユーザーはメールアドレスではなくユーザー名で表示され、MagicDNS の接尾辞は `ts.net` ではなく `dns.base_domain` の値になる。`tailscale update` は、`tailscaled` が配布元に問い合わせて新しいバージョンを調べるので、コントロールサーバーとは関係なく動く。
