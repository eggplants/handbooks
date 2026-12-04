# `headscale` とはなにか

Tailscale の SaaS は便利だが、端末の一覧、鍵、ポリシーといった tailnet の管理情報を、他社のサーバーに預けることになる。自前のサーバーで管理したいときのために、コントロールサーバーを互換の API で実装したソフトウェアが、headscale である。

![端末は headscale に鍵と設定を問い合わせ、通信は端末どうしが直接行う](../images/headscale-roles.svg)

headscale は、Tailscale のクライアントがコントロールサーバーに期待する役割を、一つのプロセスで引き受ける。ノードの登録と認証、各ノードへの IP アドレスの割り当て、WireGuard の公開鍵の交換、ポリシーの配布、MagicDNS の設定の配信が、その中身である。通信は端末どうしの直接のやり取りで、headscale は通らない。

## 実装されている機能

headscale のドキュメントの Features の項は、次の機能に対応していると書いている。

- ノードの登録（Web 認証と auth key）、OIDC によるログイン
- MagicDNS、split DNS、独自の DNS レコード
- タグ、サブネットルーター、exit node、`autoApprovers`、経路の冗長化
- grants と ACL によるポリシー、Tailscale SSH
- 内蔵の DERP サーバー、Taildrop、Taildrive

一方、Funnel、`tailscale serve` の HTTPS、ネットワークフローのログは、実装されていない。

## ユーザーがノードの所有者になる

headscale は、ノードを、所有者のユーザーで区切る。ユーザーは、ポリシーの `alice@` のような書き方で指す。

## 本書での扱い

この部では headscale 0.29.8 を使って、導入、設定、ユーザーとノードの管理、DNS と DERP、OIDC、運用を説明する。実行例は、本書の環境（Docker のネットワークに置いた `hs` コンテナ）で動かしたもので、`headscale` コマンドは、すべて `hs` の中で実行している。

```console
$ headscale version
headscale version v0.29.8
commit: 5aeae67c551d681f79e14be45eddac093c604de8
build time: 2026-11-26T15:59:10Z
built with: go1.27.4 linux/amd64
```
