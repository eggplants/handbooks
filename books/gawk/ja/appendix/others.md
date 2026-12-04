# `mawk` や BusyBox の awk との違い

`awk` というコマンドが gawk とは限らない。Debian 系では `mawk` が、BusyBox を使う環境では BusyBox の awk が、`awk` の名前で入っていることがある。gawk のスクリプトをそのまま渡すと、どうなるかを実行して確かめた。この環境の `mawk` は 1.3.4（20260302）、BusyBox は 1.38.0 である。

## 実装を見分ける

```console
$ mawk -W version | head -1
mawk 1.3.4 20260302
$ busybox awk 2>&1 | head -1
BusyBox v1.38.0 (Ubuntu 1:1.38.0-3ubuntu4) multi-call binary.
$ gawk --version | head -1
GNU Awk 5.4.2, API 4.1, PMA Avon 8-g1, (GNU MPFR 4.2.2, GNU MP 6.3.0)
```

## `gawk` の関数が無いとき

`mawk` は、gawk の関数を知らないので、エラーで止まる。

```console
$ mawk 'BEGIN { n = split("c a b", x); asort(x); print x[1] }'
mawk: line 2: function asort never defined
$ mawk 'BEGIN { print typeof(x) }'
mawk: line 2: function typeof never defined
$ mawk 'BEGIN { print gensub(/a/, "b", "g", "aa") }'
mawk: line 2: function gensub never defined
```

BusyBox の awk は `gensub()` を持っているが、`typeof()` は持たない。

```console
$ busybox awk 'BEGIN { print gensub(/a/, "b", "g", "aa") }'
bb
$ busybox awk 'BEGIN { print typeof(x) }'
awk: cmd. line:1: Call to undefined function
```

## 気づかないうちに、動作が変わるもの

エラーで止まってくれる場合は、まだ気づける。注意が要るのは、エラーを出さずに、動作が変わるものである。

**`mawk` では、`BEGINFILE` は特別なパターンではなく、ただの変数として扱われる**。初期化されていない変数は偽なので、`BEGINFILE { print "x" }` のアクションは一度も実行されず、エラーも出ない。

```console
$ gawk 'BEGINFILE { print "start" } FNR == 1' staff.txt
start
alice 4.00 10
$ mawk 'BEGINFILE { print "start" } FNR == 1' staff.txt
alice 4.00 10
```

`mawk` は、`\s` のような gawk 独自のエスケープも、特別扱いしない。

```console
$ echo 'a b  c' | gawk '{ gsub(/\s+/, "_"); print }'
a_b_c
$ echo 'a b  c' | mawk '{ gsub(/\s+/, "_"); print }'
a b  c
```

## 日本語の文字数

`mawk` と BusyBox の awk は UTF-8 のロケールでも、`length()` が文字数ではなくバイト数を返す。

```console
$ gawk 'BEGIN { print length("あいう") }'
3
$ mawk 'BEGIN { print length("あいう") }'
9
$ busybox awk 'BEGIN { print length("あいう") }'
9
```

## 拡張のオプションが無いとき

`mawk` は、`--csv` のような gawk のオプションを受け付けない。

```console
$ mawk --csv '{ print NF }' quoted.csv
mawk: not an option: --csv
```

## どこでも動くスクリプトを書くには

POSIX の awk にある機能（パターンとアクション、`getline`、`printf`、配列、`sub()` / `gsub()` / `match()`、`split()`、`substr()` など）だけで書けば、gawk、`mawk`、BusyBox のどれでも動きやすい。gawk の拡張を使うなら、シバンに `gawk` と明記し、`awk` と書かない。gawk が入っているかは、`command -v gawk` で確かめられる。
