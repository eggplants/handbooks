# `-M` / `-m` / `--trim` / `--stats`: 出力の量を抑える

結果が多すぎる、行が長すぎる、といったときに、出力の量を抑えるオプションがある。

## `-M`: 長い行を省く

`-M`（`--max-columns`）は、指定した長さより長い行を、出力しない。長さの単位は文字ではなくバイトである。`vendor/lib.js` は、1 行がとても長い。

```console
$ rg -M 60 acme vendor/lib.js
1:[Omitted long line with 1 matches]
```

行そのものの代わりに、省略したことを示すメッセージが出力された。`--max-columns-preview` を付けると、行の先頭の部分と、残りに含まれる一致の数を表示する。

```console
$ rg -M 60 --max-columns-preview acme vendor/lib.js
1:!function(){var _=function(a){return a+1};var _=function(a){ [... 1 more match]
```

`-M 0` は、長さの制限を外す。設定ファイルで `-M` を既定にしたときに、1 回だけ外したい場合に使う。

## `-m`: 1 ファイルあたりの件数を限る

`-m`（`--max-count`）は、1 つのファイルから出力する、一致した行の数を限る。

```console
$ rg -m 1 -n def src/acme/config.py src/acme/utils.py
src/acme/utils.py
4:def format_duration(seconds):

src/acme/config.py
7:def load_config(path=DEFAULT_PATH):
```

すべてのファイルの合計ではなく、ファイルごとの上限である。

## `--max-bytes`: 読むバイト数を限る

`--max-bytes` は、1 つのファイルから読むバイト数を限る。一致が、ファイルの先頭のヘッダーにあることが分かっているときに、大きなファイルを最後まで読まずに済む。

```console
$ rg --max-bytes 100 def src/acme/utils.py
4:def format_duration(seconds):
```

## `--trim`: 行頭の空白を省く

`--trim` は、出力する行の先頭にある空白（字下げ）を取り除く。

```console
$ rg --trim TODO src/acme/config.py
8:# TODO: support the ACME_CONFIG environment variable
```

## `--stats`: 検索の統計を出す

`--stats` は、結果のあとに、一致した行や部分の数、検索したファイルの数、かかった時間などを出力する。時間は実行のたびに変わる。

```console
$ rg --stats TODO src
src/acme/config.py
8:    # TODO: support the ACME_CONFIG environment variable

src/acme/server.py
28:    # TODO: shut down gracefully on SIGTERM


2 matches
2 matched lines
2 files contained matches
5 files searched
144 bytes printed
2458 bytes searched
0.000032 seconds spent searching
0.002254 seconds total
```
