# ホストの簡易調査スクリプト

ARTEX が動いている検証環境に、読み取り専用のスクリプトを走らせた。七つの指標が出た。ワーカーが `curl` を待っているあいだに走らせると、そのワーカーのプロセスまで、環境変数から見つかった。次に、ARTEX のない環境へ走らせると、指標は 0 件だった。

`detections/triage/artex_host_triage.py` は、疑わしいホストの上で、ARTEX が動いたかを調べる。SIEM も、ネットワークのセンサーもない状況で、ホストの手元に立つ人のためのものである。Python 3 の標準ライブラリだけで動き、何もインストールせず、何も書かない。リポジトリには SIEM 向けの [「Sigma と Suricata のルール」](rules.md)もあるが、これは、ホストの上の状態だけを見る。

## 動かし方

ホストではスクリプトをそのまま動かす。検証環境では ARTEX のコンテナと、ネットワークとプロセスの空間を共有する、使い捨てのコンテナの中で動かした。`ss` と Python 3 が要るため、[「ARTEX が標的に残すもの」](traces.md)で作った `forensics` のイメージを使う。

| 引数 | 働き |
|---|---|
| `--data-dir PATH` | ARTEX のデータのディレクトリ。記録用の CA、索引、本文の置き場を探す（繰り返せる） |
| `--log PATH`、`--log-dir PATH` | 印を探すログのファイルと、ディレクトリ。ディレクトリは、下まで走査し、`.gz`、`.bz2`、`.xz` も展開する。`.zst` と `.lz4` は、読めないので、中身を調べなかったと注意書きに出す |
| `--pg-dsn DSN` | データベースの接続。`ARTEX_PG_DSN` でもよい。`psql` があれば、テーブルを数える |
| `--ports-from FILE` | `ss` などの代わりに、保存した待ち受けの一覧を読む |
| `--proc-from FILE` | `/proc` の代わりに、保存したプロセスの環境変数のダンプを読む（イメージの解析用） |
| `--json` | 結果を JSON で出す |
| `--exit-code` | 指標が一つでもあれば、終了コードを 1 にする。既定は、いつも 0 |
| `--self-test` | 内蔵の試験を動かして、終わる |

## 動いている ARTEX に走らせる

ワーカーが動いているあいだに、走らせた。出力から、根拠と注意の行を除いてある。

```console
$ docker run --rm --net container:artex --pid container:artex \
    -v "$PWD/data:/app/data:ro" -v "$PWD/triage:/t:ro" forensics \
    python3 /t/artex_host_triage.py --data-dir /app/data | grep -vE 'grounded in|caveat:'
ARTEX host triage — read-only; findings are triage leads, not attribution.
Use only on a host you own or are authorized in writing to inspect.

7 indicator(s) fired:

  [HIGH  ] ARTEX recording-proxy loopback port is listening
           a process is listening on *:8788 (ARTEX --proxy default 127.0.0.1:8788)

  [HIGH  ] ARTEX recording-proxy env injection in a running process
           pid 96 (bash): HTTP_PROXY=http://127.0.0.1:8788 with SSL_CERT_FILE=/app/data/traffic/_ca/mitmproxy-ca-cert.pem — the worker proxyEnv signature (routes through a proxy and trusts a mitmproxy CA)

  [HIGH  ] ARTEX recording-proxy env injection in a running process
           pid 97 (sleep): HTTP_PROXY=http://127.0.0.1:8788 with SSL_CERT_FILE=/app/data/traffic/_ca/mitmproxy-ca-cert.pem — the worker proxyEnv signature (routes through a proxy and trusts a mitmproxy CA)

  [MEDIUM] ARTEX default admin-UI port is listening
           a process is listening on *:8787 (ARTEX --addr default :8787)

  [MEDIUM] ARTEX recording-proxy MITM CA certificate present
           found /app/data/traffic/_ca/mitmproxy-ca-cert.pem

  [MEDIUM] ARTEX recording-proxy traffic index store present
           found /app/data/traffic/_index/index.sqlite

  [LOW   ] ARTEX recording-proxy body blob store present
           found /app/data/traffic/_blobs/

Notes:
  - log-marker check skipped (no --log / --log-dir).
  - PostgreSQL schema check skipped (no --pg-dsn / ARTEX_PG_DSN). To check by hand, run this read-only query against the suspected store:
        psql <DSN> -c "SELECT count(*) FROM information_schema.tables WHERE table_schema='public' AND table_name IN ('exploration_nodes', 'exploration_edges', 'exploration_anchors', 'assets', 'companies', 'activity', 'agent_prompts');"
        (a count at or near 7 of these tables together is the dual-graph tell; db/schema.sql)
```

七つは、三つの種類に分かれる。

| 種類 | 指標 | 強さ |
|---|---|---|
| ポート | 8788 番（記録プロキシ）と 8787 番（画面と API）で、待ち受けている | 8788 番は HIGH、8787 番は MEDIUM。どちらも、起動のオプションで変えられる |
| プロセスの環境変数 | プロキシの変数と、CA を信頼させる変数が、同じプロセスにある（「Traffic Capture」がオンのとき） | HIGH |
| ファイル | `traffic/_ca/` の CA 証明書、`_index/index.sqlite`、`_blobs/` | MEDIUM と LOW |

いちばん強いのはプロセスの環境変数である。System settings の「Traffic Capture」をオンにすると（既定はオフ）、ARTEX がワーカーの `Bash` で起動するコマンドに、プロキシの変数（`HTTP_PROXY`、`HTTPS_PROXY`、`ALL_PROXY`）と、CA を信頼させる変数（`SSL_CERT_FILE`、`CURL_CA_BUNDLE` など）を渡す（ソースによる）。変数の名前はソースに書き込まれていて、値だけが設定で変わる（スクリプトの README による）。実行ファイルの名前や、ポートを変えても、この組は残る。ただし、見られるのは、ワーカーの道具が動いているあいだだけである。上の出力でも、`bash` と `sleep` は、`curl` の前の待ちの最中のプロセスだった。「Traffic Capture」がオフのあいだは、記録用のプロキシの変数も CA の変数も渡らない（グローバルプロキシを設定していれば、そのプロキシの変数だけが渡る）。記録のプロキシを使わない設定（`-proxy ''` など）の ARTEX にも、この組は出ない。スクリプトの注意書きもそう述べている。

## 会話の記録から、印を探す

`--log-dir` に、ログのディレクトリを渡すと、ガードの印 `【ARTEX 平台管控·非目标防御】` と、`artex-enrich/1.0`、`artex-selfupdate` を、ファイルの中から探す。ARTEX が、ツールの呼び出しを止めたときの印は、会話の記録に残る。検証環境のデータの `transcripts/` を渡すと、次のとおりになった。

```console
$ docker run --rm -v "$PWD/data:/app/data:ro" -v "$PWD/triage:/t:ro" forensics \
    python3 /t/artex_host_triage.py --data-dir /app/data --log-dir /app/data/transcripts \
    | grep -E 'indicator\(s\)|^  \[' | sort | uniq -c
      1 14 indicator(s) fired:
     11   [HIGH  ] ARTEX platform-guard audit-log framing marker in log
      1   [LOW   ] ARTEX recording-proxy body blob store present
      1   [MEDIUM] ARTEX recording-proxy MITM CA certificate present
      1   [MEDIUM] ARTEX recording-proxy traffic index store present
```

印は 11 のファイルで見つかった。同じ実行で、ポートとプロセスの指標が出ていないのは、ARTEX のコンテナと空間を共有せずに、動かしたからである。このスクリプトの注意書きにあるとおり、防御ガイドや ARTEX のソースを引用しただけのログにも、この印は出る。見つかったファイルは手で開いて確かめる。

## ARTEX のない環境

ARTEX のない環境へ走らせると、指標は 0 件で、そのことが安全の証拠にならないと、スクリプト自身が言う。

```console
$ docker run --rm -v "$PWD/empty:/data:ro" -v "$PWD/triage:/t:ro" forensics \
    python3 /t/artex_host_triage.py --data-dir /data
ARTEX host triage — read-only; findings are triage leads, not attribution.
Use only on a host you own or are authorized in writing to inspect.

No ARTEX indicators fired in the checks that ran.
This is NOT a clean bill of health: an operator can rename the binary,
move the data directory, or change the ports. Absence is not safety.
```

出力の続きはログの確認と、データベースの確認を省いたという注記で、上の例と同じである。`--exit-code` を付けると、指標がなければ 0、あれば 1 で終わる。ARTEX のない環境では 0、検証環境のデータのディレクトリでは 1 だった。

## データベースを調べる

`--pg-dsn` に接続を渡すと、`psql` があるとき、ARTEX の探索グラフのテーブルが、そろっているかを数える。`psql` がないと、スクリプトは、手で実行する SQL を表示する。検証環境のデータベースに、その SQL を実行すると、7 が返った。

```console
$ docker exec pg psql -U artex -d artex -Atc "SELECT count(*) FROM information_schema.tables WHERE table_schema='public' AND table_name IN ('exploration_nodes', 'exploration_edges', 'exploration_anchors', 'assets', 'companies', 'activity', 'agent_prompts');"
7
```

7 つのテーブルが、そろっていることが、ARTEX のデータベースの目印になる。1 つや 2 つだけ名前が重なるデータベースは、ARTEX のものとは限らない。

## 手で調べる

スクリプトを置けないホストでは、ポートを、`ss` か `netstat` で確かめる。

```console
$ ss -ltn | grep -E ':8787|:8788'
LISTEN 0      4096               *:8788             *:*          
LISTEN 0      4096               *:8787             *:*
```

この例は ARTEX のコンテナの中で、実行した。待ち受けの指定を変えた ARTEX には、当たらない。空のときも、そのホストの開いたポートの全体と、管理用の画面が動いていないかを、見直す。

## JSON で受ける

`--json` を付けると、`findings`（指標の配列）と `notes`（注意書きの配列）を持つオブジェクトが返る。`findings` の各要素は `check`（検査の名前）、`severity`、`title`、`detail`、`source`（根拠にしたソースのファイル）、`caveat`（注意）を持つ。たとえば、CA 証明書の指標は、`check` が `recording-proxy-ca`、`severity` が `medium` で、`source` が `traffic/traffic.go` だった。ほかのシステムへ渡すときに使う。

## 知っておくこと

- ホストの上で動かす、読み取り専用の調査である。何もインストールせず、何も書かない。
- いちばん強い手がかりは、ワーカーのプロセスの環境変数である。ただし、「Traffic Capture」がオンで、ワーカーが動いているあいだしか見えない。
- ほかのユーザーのプロセスの環境変数は、root で動かさないと読めない。読めなかったプロセスの数は、注意書きに出る。
- 指標が 0 件でも、安全とは言えない。実行ファイルの名前、データのディレクトリ、ポートは、変えられる。
- 見つかった指標は、手がかりで、ARTEX だと決める根拠にはならない。MITM の試験用の道具でも、同じ変数が出る。
- `--proc-from` に使うダンプには、すべてのプロセスの環境変数が入る。秘密を含みうるので、扱いに注意する。
