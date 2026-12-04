# `tailscale` コマンド一覧

`tailscale --help` が出すサブコマンドの一覧である。本書の説明がある章をリンクした。バージョンは 1.104.7 である。

## 接続と設定

| コマンド | 内容 | 本書の章 |
|---|---|---|
| `tailscale up` | tailnet に接続する。必要なら、ログインする | [「`tailscale up`: tailnet に参加する」](../basics/up.md) |
| `tailscale down` | 接続をやめる。ログインの結果は残る | [「`tailscaled` と `tailscale` の関係」](../client/README.md) |
| `tailscale set` | 指定した設定だけを変える | [「`tailscale up` / `tailscale set`: 設定を変える」](../client/up-set.md) |
| `tailscale get` | 設定の現在の値を出す | 同上 |
| `tailscale login` | ログインだけを行う | [「ログインの方法」](../client/login.md) |
| `tailscale logout` | ノードの鍵を失効させて、tailnet から離れる | 同上 |
| `tailscale switch` | ログイン中の別のアカウントに切り替える | 同上 |
| `tailscale configure` | ホストの設定を、機能に合わせて変える | 未説明 |
| `tailscale syspolicy` | MDM とシステムポリシーの設定を診断する | 未説明 |

## 状態の確認と診断

| コマンド | 内容 | 本書の章 |
|---|---|---|
| `tailscale status` | `tailscaled` と、ノードの状態を出す | [「`tailscale status` / `tailscale ip`: 仲間と IP アドレスを調べる」](../basics/status.md) |
| `tailscale ip` | Tailscale の IP アドレスを出す | 同上 |
| `tailscale ping` | Tailscale の層でノードに ping し、経路を調べる | [「`tailscale ping`: 通信の経路を確かめる」](../basics/ping.md) |
| `tailscale netcheck` | ローカルのネットワークの状態を分析する | 同上 |
| `tailscale whois` | IP アドレスから、ノードと所有者を出す | [「`tailscale nc` / `tailscale whois`: 接続と相手を調べる」](../client/nc-whois.md) |
| `tailscale whoami` | このノードの名前と所有者を出す | 同上 |
| `tailscale dns` | DNS の転送の状態を診断する | [「MagicDNS: 名前で呼ぶ」](../client/dns.md) |
| `tailscale metrics` | 指標を出す | [「困ったときの調べ方」](../client/diagnose.md) |
| `tailscale bugreport` | 報告用の識別子を出す | 同上 |
| `tailscale version` | バージョンを出す | [「Tailscale の導入」](../intro/install.md) |
| `tailscale licenses` | オープンソースのライセンスの情報を出す | 未説明 |

## 通信と共有

| コマンド | 内容 | 本書の章 |
|---|---|---|
| `tailscale nc` | ノードのポートに、標準入出力をつなぐ | [「`tailscale nc` / `tailscale whois`: 接続と相手を調べる」](../client/nc-whois.md) |
| `tailscale ssh` | Tailscale のノードに SSH で入る | [「`tailscale ssh`: 鍵なしで SSH する」](../client/ssh.md) |
| `tailscale file` | ファイルを送る、受け取る | [「`tailscale file`: ファイルを送る」](../client/file.md) |
| `tailscale serve` | ローカルのサービスを tailnet に公開する | [「`tailscale serve`: ポートを tailnet に公開する」](../client/serve.md) |
| `tailscale funnel` | ローカルのサービスをインターネットに公開する | [「`headscale` では動かない機能」](../client/saas-only.md) |
| `tailscale service` | Tailscale Services を操作する | 未説明 |
| `tailscale exit-node` | exit node にできるノードを一覧する | [「exit node: 通信をまとめて中継する」](../client/exit-node.md) |
| `tailscale drive` | ディレクトリを tailnet に共有する | [「`headscale` では動かない機能」](../client/saas-only.md) |
| `tailscale cert` | TLS 証明書を取る | 同上 |
| `tailscale lock` | tailnet lock を操作する | 同上 |
| `tailscale appc-routes` | App Connector が持つ経路を出す | 未説明 |

## そのほか

| コマンド | 内容 |
|---|---|
| `tailscale web` | `tailscale` を操作するための Web サーバーを動かす。NAS のように、画面で操作したい機器向けである |
| `tailscale systray` | システムトレイのアプリケーションを動かす |
| `tailscale update` | 最新、または指定したバージョンに更新する |
| `tailscale wait` | Tailscale のインターフェースと IP アドレスが使えるようになるまで待つ |
| `tailscale completion` | シェルの補完のスクリプトを出す |

## 共通のフラグ

`--socket` は、`tailscaled` のソケットのパスを指定する。既定は `/var/run/tailscale/tailscaled.sock` である。
