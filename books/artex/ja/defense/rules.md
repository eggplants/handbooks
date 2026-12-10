# Sigma と Suricata のルール

`sigma check` は、リポジトリの Sigma ルールに、エラーも注意も 0 件と答えた。書式が正しいことは、これで確かめられた。しかし、ルールが ARTEX の実際の通信や記録に当たるかは、別の問いである。この節はその二つを分けて書く。

```console
$ UV_EXCLUDE_NEWER=2026-12-03T00:00:00Z uv pip install "sigma-cli==3.1.0" pysigma-backend-splunk
$ sigma check detections/sigma/
=== Summary ===
Found 0 errors, 0 condition errors and 0 issues.
No rule errors found.
No condition errors found.
No validation issues found.
```

`sigma check` の出力は末尾の五行を示した。使い捨てのコンテナの中で、pySigma 1.5.1、`pysigma-backend-splunk` 2.1.0 を入れた。`sigma-cli` は、リポジトリの README が基準にしている 3.1.0 に固定した。そのとき PyPI には 4.1.2 もあったが、試していない。

## `detections/` に入っているもの

リポジトリの `detections/` には、防御側が使うものが、種類ごとに置かれている。

| 場所 | 中身 |
|---|---|
| `sigma/` | 単体のルールが 5 つ。`artex-enrich/1.0` の User-Agent、`artex-selfupdate` の出口の通信、ガードの印、記録用の CA のファイル、破壊的なコマンドの探索 |
| `sigma/correlation/` | 相関のルールが 4 つ。単体のルールを、ID で参照する |
| `suricata/artex.rules` | ネットワークのルールが 3 つ（sid 1000001 から 1000003） |
| `indicators/` | 指標の一覧。CSV が 7 行で、同じ内容の MISP のイベントがある |
| `attack/` | ルールが付けた技法を集めた、ATT&CK Navigator のレイヤー |
| `triage/` | ホストの簡易調査のスクリプト（[「ホストの簡易調査スクリプト」](triage.md)） |
| `tests/` | Docker だけで動く回帰テスト。本書では、動かしていない |

ルールの `status` はすべて `experimental` である。README も、静的な文字列は変えられるので、見つからないことは安全の証拠にならない、と断っている。

## ルールごとに、実機で何が確かめられたか

ルールが見る文字列を、ARTEX を動かした検証環境で探した。確かめられたものと、確かめられなかったものが、はっきり分かれた。

| ルール | 見るもの | 本書の観察 |
|---|---|---|
| `artex_enrich_user_agent`、相関の `enrich_scan_velocity` と `enrich_fanout`、Suricata の sid 1000001 と 1000002 | `artex-enrich/1.0` の User-Agent | このバージョンでは、送られなかった。呼び出す処理が、ソースにない（[「ARTEX が標的に残すもの」](traces.md)） |
| Suricata の sid 1000003 | `norma/` で始まる User-Agent | `WebFetch` の通信に、`norma/0.4` が出た |
| `artex_guard_audit_framing`、相関の `guard_block_burst` と `guard_marker_then_destructive` | 印 `【ARTEX 平台管控·非目标防御】` | 会話の記録（`data/transcripts/`）の 11 ファイルに、残っていた |
| `artex_recording_proxy_ca` | `_ca/` の下の `mitmproxy-ca-cert.pem` | `data/traffic/_ca/mitmproxy-ca-cert.pem` が、実際にあった |
| `artex_selfupdate_egress` | `artex-selfupdate` の User-Agent | ソースにある。通信としては、観察していない |
| `destructive_command_hunting` | `rm -rf`、`DROP DATABASE` などのコマンド | 一般の探索用で、ARTEX 固有ではない |

つまり、`artex-enrich/1.0` に頼るルールはこのバージョンの ARTEX には当たらない可能性が高い。ほかのバージョンでは、この文字列を送る処理が、つながっているかもしれない。そのときのために、ルールを外す理由はない。ただ、当たらないことを、ARTEX が来ていない証拠にしてはならない。

## 変換する

Sigma のルールはそのままでは検索できない。使っている製品の検索に、変換する。単体のルールは 1 つのファイルで変換できる。

```console
$ sigma convert -t splunk --without-pipeline detections/sigma/artex_enrich_user_agent.yml
Parsing Sigma rules
"cs-user-agent"="artex-enrich/1.0"
```

相関のルールは基にした単体のルールを、ID で参照する。相関のファイルだけを渡すと、参照を解決できずに、失敗する。ディレクトリごと渡すと、変換できる。

```console
$ sigma convert -t splunk --without-pipeline detections/sigma/correlation/artex_enrich_fanout.yml
Parsing Sigma rules
Error: Error while converting: Rule '34adfa15-1696-4322-afc0-f69988e9cc1e' not found in rule collection
$ sigma convert -t splunk --without-pipeline detections/sigma/ | grep -B3 -A2 'dc("cs-host")'
"cs-user-agent"="artex-enrich/1.0"

| bin _time span=10m
| stats dc("cs-host") as value_count by _time "c-ip"

| search value_count >= 20
```

相関のルールはしきい値と時間の幅を持つ。ディレクトリを変換した出力から、読み取れた値を並べる。リポジトリの README はこれを控えめな初期値として、環境の平常に合わせて調整するように、勧めている。

| 相関のルール | まとめる単位 | 幅 | しきい値 |
|---|---|---|---|
| `enrich_scan_velocity` | 送信元の `c-ip` | 5 分 | `artex-enrich/1.0` の要求が 30 件以上 |
| `enrich_fanout` | 送信元の `c-ip` | 10 分 | 別々の `cs-host` が 20 以上 |
| `guard_block_burst` | `host` | 10 分 | ガードの印が 5 件以上 |
| `guard_marker_then_destructive` | `host` | 30 分 | ガードの印と、破壊的なコマンドの両方 |

`--without-pipeline` は、ルールの中の汎用のフィールド名（`cs-user-agent`、`cs-host`、`CommandLine`）を、そのまま出す。自分のログの形に合わせるには、この指定を外して、`-p` で製品のパイプラインを選ぶ。

### バックエンドによる違い

README によると、変換できる範囲は、製品で違う。

| バックエンド | 変換できるもの |
|---|---|
| Splunk（`-t splunk`）、Elasticsearch の EQL（`-t eql`）、Grafana Loki（`-t loki`） | 単体と相関のすべて |
| Elasticsearch の Lucene（`-t lucene`）、OpenSearch（`-t opensearch_lucene`）、Microsoft の `kusto` | 単体の 5 つだけ。相関は、製品の側で書く |

本書では Splunk だけを試した。ほかのバックエンドは README の記述である。

## Suricata のルール

ネットワークのルールは `suricata/artex.rules` にある。3 つの `alert http` で、`artex-enrich/` の User-Agent（存在と、同じ送信元から 300 秒のうちに 30 件に達する高い頻度の 2 つ）と、`norma/` の User-Agent（存在）を探す。ルールの冒頭のコメントが範囲を限っている。

- 見えるのは、平文の HTTP か、TLS を終端するプロキシや WAF で復号して検査する通信だけである。エンドツーエンドで暗号化された通信の中の User-Agent は、見えない。
- `curl` や `nmap` など、ほかのワーカーの道具はそれぞれの既定の User-Agent を使うので、ARTEX 固有の印がない。ルールはこの 2 つの User-Agent に限っている。
- `artex-selfupdate` は、GitHub への HTTPS なので、ネットワークでは見えない。ルールには入っていない。

本書では Suricata を動かしていない。`norma/0.4` が、`WebFetch` の通信に実際に出ることは、パケットの観察で確かめた。

## 指標の一覧

`indicators/artex_indicators.csv` は、ARTEX が出す固有の印を、一つの表にしたものである。ルールを持たない行はホストの上で調べる。

| 指標 | 値 | 見る場所 | ルール |
|---|---|---|---|
| `artex-enrich/1.0` | HTTP の User-Agent | 標的の側 | Sigma と Suricata |
| `artex-selfupdate` | HTTP の User-Agent | 出口の通信 | Sigma |
| ガードの印 | `【ARTEX 平台管控·非目标防御】` | 監査と会話の記録 | Sigma |
| 8787 番 | 待ち受けの既定のポート | ホスト | なし（`ss` などで調べる） |
| `127.0.0.1:8788` | 記録プロキシの既定のアドレス | ホスト | なし（`ss` などで調べる） |
| `mitmproxy-ca-cert.pem` | 記録用の CA 証明書のファイル | ホスト | Sigma |
| `exploration_nodes` | データベースのテーブル | データベース | なし（SQL で調べる） |

MISP のイベントも同じ行を持つ。ルールがある印は `to_ids` が付き、ホストのポートとテーブルは付かない。

## 知っておくこと

- Sigma の書式の検証はエラーも注意も 0 件だった。ルールが当たるかは、別に確かめる。
- `artex-enrich/1.0` に頼るルールは、このバージョンの通信では当たらないはずである。この User-Agent は標的に届かなかった。ルールを実際の通信に当てる試験はしていない。
- `norma/0.4`、ガードの印、記録用の CA のファイルは実機で確かめられた。
- 相関のルールはディレクトリごと変換する。しきい値は環境の平常に合わせる。
- 手がかりは、どれも書き換えられる。見つからないことは、安全の証拠にならない。
