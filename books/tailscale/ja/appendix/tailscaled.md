# `tailscaled` のフラグと環境変数

`tailscaled --help` が示すフラグのうち、日常で使うものをまとめる。パッケージで入れたときは、`/etc/default/tailscaled` の `FLAGS` に書くと、systemd のサービスが読む。バージョンは 1.104.7 である。

## 主なフラグ

| フラグ | 内容 |
|---|---|
| `--socket` | サービス用の Unix ソケットのパス。既定は `/var/run/tailscale/tailscaled.sock` |
| `--state` | 状態ファイルの絶対パス。`mem:` なら、状態を保存せず、一時的なノードになる |
| `--statedir` | 状態、TLS 証明書、受け取ったファイルなどを置くディレクトリ |
| `--port` | WireGuard と直接の通信に使う UDP ポート。`0` は、自動で選ぶ。パッケージの `PORT` の既定は `41641` |
| `--tun` | 仮想インターフェースの名前。`userspace-networking` なら、TUN を使わない（[「`--tun=userspace-networking`: root なしで動かす」](../client/userspace.md)） |
| `--socks5-server` | SOCKS5 のサーバーの待ち受けアドレス（例: `localhost:1055`） |
| `--outbound-http-proxy-listen` | HTTP のプロキシの待ち受けアドレス |
| `--no-logs-no-support` | ログの送信を止める。サポートも受けられなくなる |
| `--config` | 設定ファイルのパス |
| `--debug` | デバッグ用のサーバーの待ち受けアドレス |
| `--verbose` | ログの詳しさ。大きいほど詳しい |
| `--cleanup` | システムの状態を片づけて終了する |
| `--version` | バージョンを出して終了する |

## 環境変数

`tailscaled` が読む環境変数のうち、本書で触れたものを挙げる。

| 環境変数 | 内容 |
|---|---|
| `TS_NO_LOGS_NO_SUPPORT` | `true` なら、`--no-logs-no-support` と同じに、ログの送信を止める |
| `TS_LOG_TARGET` | ログの送り先を、既定の Tailscale のサーバーから変える |
| `TS_DEBUG_FIREWALL_MODE` | ファイアウォールの操作に使う方式を、`iptables`、`nftables`、`auto` から選ぶ |

公式のコンテナのイメージが読む環境変数（`TS_AUTHKEY`、`TS_HOSTNAME`、`TS_EXTRA_ARGS` など）は、[「コンテナを tailnet に参加させる」](../recipes/container.md)にまとめた。

## ログの送信について

`tailscaled` は、コントロールサーバーが指示すれば、動作のログを Tailscale 社のサーバーに送る。headscale の設定の `logtail.enabled` は、既定で無効である。設定ファイルの説明は、有効にするとクライアントのログが Tailscale 社に送られると書いている（[「`config.yaml`: 設定ファイル」](../headscale/config.md)）。本書の実行例は、念のため、すべての `tailscaled` を `--no-logs-no-support` で動かした。
