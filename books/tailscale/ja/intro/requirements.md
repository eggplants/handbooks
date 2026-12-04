# 動作環境

自分の端末で Tailscale が動くかは、OS と、ネットワークへの出口で決まる。

## クライアントが動く OS

`tailscaled` は Linux、Windows、macOS で動き、FreeBSD と OpenBSD では対応の度合いが機能によって違う。iOS と Android のアプリも同じコードを使っている。macOS、iOS、Windows の GUI アプリは、`tailscaled` に小さな画面を被せたもので、その画面の部分は非公開である。これらはリポジトリの README に書かれている範囲である。

本書の実行例は Linux（Debian 13）のコンテナで動かした。`tailscale` コマンドの使い方は OS が変わっても共通だが、`tailscaled` の起動の仕方（systemd のサービス、Windows のサービス、macOS のアプリ）は OS ごとに違う。

## 必要な権限

`tailscaled` は、仮想のネットワークインターフェース（TUN デバイス）を作り、経路を変えるので、Linux では root か `CAP_NET_ADMIN` が要る。権限がない環境のために、TUN を使わない `--tun=userspace-networking` もある（[「`--tun=userspace-networking`: root なしで動かす」](../client/userspace.md)）。サブネットルーターと exit node にする端末は、さらに IP フォワーディングを有効にする（[「サブネットルーター: LAN をつなぐ」](../client/subnet.md)）。

## ネットワーク

端末が NAT の内側にいても、外向きの通信（UDP と HTTPS）が出られれば、参加できる。ルーターで受け付けるポートを開ける必要はない。直接の通信が成り立たないネットワークでは、DERP が代わりに運ぶので、遅くなるだけでつながりは保たれる。

headscale を使う場合は、コントロールサーバーに端末から届く必要がある。headscale のドキュメントは、公開用の IP アドレスを持つサーバーで、HTTPS（443 番）を使うことを勧めている。本書の実行例は Docker のネットワークの中で完結させるために、HTTP の `http://hs:8080` を使った。
