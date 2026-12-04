# Tailscale とはなにか

Tailscale は、WireGuard を使って端末どうしを直接つなぐ、メッシュ型の VPN である。端末の一台一台が `tailscaled` を動かし、同じ tailnet に参加した相手とだけ、暗号化した通信を交わす。クライアントのソースコードは [github.com/tailscale/tailscale](https://github.com/tailscale/tailscale) で公開されていて、Go で書かれ、ライセンスは BSD-3-Clause である。本書では、操作に使う `tailscale` コマンドと、常駐する `tailscaled` を合わせて Tailscale と呼ぶ。

## 二つの役割に分かれた構成

従来の VPN は、拠点に置いた VPN サーバーにすべての通信を集めるのが普通だった。Tailscale は役割を二つに分け、通信そのものはサーバーを通さない。

一つはコントロールサーバーで、端末が参加するときの認証、各端末の WireGuard の公開鍵と IP アドレスの管理、「誰が誰と通信してよいか」というポリシーの配布を受け持つ。端末の通信はここを通らない。もう一つは端末どうしの通信で、`tailscaled` が WireGuard で相手に直接送る。

![コントロールサーバーは鍵と設定を配るだけで、通信は端末どうしが直接行う](../images/control-and-data.svg)

直接つながらないときだけ、DERP（Designated Encrypted Relay for Packets）というリレーサーバーが通信を中継する。通信は WireGuard で暗号化されたまま運ばれるので、DERP の運営者にも中身は読めない。どちらの経路を使っているかは、`tailscale status` と `tailscale ping` で確かめられる（[「`tailscale ping`: 通信の経路を確かめる」](../basics/ping.md)）。

## コントロールサーバーには二つの選択肢がある

コントロールサーバーの実装はクライアントの `tailscaled` と別のものである。Tailscale 社が運営するサービス（SaaS）が標準で、アカウントを作ってブラウザでログインすれば使える。ただし、サーバー側のソースコードは公開されていない。

もう一つの選択肢が、[headscale](https://github.com/juanfont/headscale) である。headscale は、Tailscale のコントロールサーバーを互換の API で再実装したオープンソースのソフトウェアで、ライセンスは BSD-3-Clause、Go で書かれている。自分のサーバーで動かし、クライアントには `--login-server` でそのアドレスを教える。

本書の実行例はすべて headscale につないで採った。SaaS と違うところは、ユーザーの表示がメールアドレスではなくユーザー名になること、MagicDNS の接尾辞が `ts.net` ではなく設定した `base_domain` になること、ログインにブラウザではなく auth key や `headscale` コマンドを使えることである。SaaS だけの機能（Funnel、`tailscale cert`、tailnet lock）は、headscale では使えないので、[「`headscale` では動かない機能」](../client/saas-only.md)にまとめた。

## 本書で使う言葉

| 言葉 | 意味 |
|---|---|
| tailnet | 同じコントロールサーバーに参加した端末の集まり。端末どうしだけが通信できる私的なネットワーク |
| ノード | tailnet に参加した端末。ラップトップも、サーバーも、コンテナも一台のノードである |
| peer | ある端末から見た、tailnet の中のほかのノード |
| MagicDNS | ノードの名前を IP アドレスに引く、tailnet の中の DNS |
| ポリシー | どのノードがどのノードのどのポートに接続してよいかを書いた規則 |
| DERP | 直接つながらない二台の通信を中継するサーバー |

用語は SaaS の公式文書に揃えた。headscale のドキュメントでは、ノードを「node」、ユーザーを「user」と呼ぶ。
