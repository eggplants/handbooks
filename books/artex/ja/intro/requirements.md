# 動作環境

ARTEX を試すだけなら、Docker の動くマシンが一台あればよい。ARTEX、PostgreSQL、標的を別々のコンテナで動かせば、ホストには何も入れずに済む。

## 対応する OS と CPU

リリースの配布物は `artex-<バージョン>-<OS>-<CPU>.zip` の名前で、次の五つがある。ほかにチェックサムの `SHA256SUMS` が付く。

| OS | CPU |
|---|---|
| Linux | amd64、arm64 |
| macOS | amd64、arm64 |
| Windows | amd64 |

コンテナイメージ `ghcr.io/jiwoochris/artex-global` は amd64 と arm64 の両方を、リリースのタグごとに公開している。

## 必要なもの

動かし方によって、用意するものが変わる。

| 動かし方 | 必要なもの |
|---|---|
| コンテナで動かす | Docker と Docker Compose。PostgreSQL 16 は Compose が起動する |
| 配布のバイナリで動かす | 接続できる PostgreSQL。起動には `start.sh`（Windows は `start.bat`）を使う |
| ソースからビルドする | Go 1.26.3 以降、Node.js、npm |

ブラウザは画面を開ければどれでもよい。本書の画面は Chrome で確かめた。

LLM の API はどの動かし方でも要る。`anthropic`（Anthropic の Messages API）、`openai`（Chat Completions API）、`openai-responses`（Responses API）の三つの形式に対応していて、OpenAI 互換のエンドポイントなら、自分で動かすローカルのモデルにもつながる。ARTEX のサーバーから、その API の URL へ出られなければならない。

## ワーカーが使うコマンド

ワーカーは `curl` や `nmap` のようなコマンドを、ARTEX を動かしているマシンの上で実行する。公式のコンテナイメージには、次のものが入っている。

| 種類 | 入っているもの |
|---|---|
| 通信の確認 | `curl`、`wget`、`dig` などの dnsutils、`ping`、`nc`、`telnet`、`whois`、`nmap` |
| 検索と加工 | `rg`（ripgrep）、`jq`、`git`、`unzip`、`vim` |
| 実行環境 | Python 3.12、Node.js 20、Playwright と Chromium |

配布のバイナリをホストで直接動かすときは、使わせたいコマンドをホストに入れておく。入っていないコマンドは、ワーカーが実行しようとして失敗する。

## 使うポート

| ポート | 用途 |
|---|---|
| 8787 | 画面と API。既定では 127.0.0.1 だけで待ち受ける |
| 8788 | 通信を記録するプロキシ |
| 5432 | PostgreSQL。ARTEX から接続する |

ポートの一覧は[「ポートとファイルの一覧」](../appendix/ports-files.md)にある。
