# 組み込み関数: 文字列と時間

名簿の氏名を大文字にそろえる、日付の文字列を秒数にして、日数を足す。そうした処理に使う関数を、まとめて見る。

## 文字列の関数

```console
$ gawk 'BEGIN { s = "Hello, World"; print length(s), toupper(s), tolower(s), substr(s, 8), index(s, "World") }'
12 HELLO, WORLD hello, world World 8
```

| 関数 | 内容 |
|---|---|
| `length(s)` | 文字数。引数を省くと `$0` |
| `substr(s, 開始, 長さ)` | 部分文字列。開始は 1 から数え、長さを省くと末尾まで |
| `index(s, t)` | `t` が最初に現れる位置（なければ 0） |
| `toupper(s)`、`tolower(s)` | 大文字、小文字にそろえる |
| `sprintf(書式, …)` | `printf` の結果を、出力せずに文字列で返す |
| `split(s, 配列, 区切り)` | 区切って配列に入れる |
| `sub()`、`gsub()`、`gensub()` | 置換（次のページ） |

`substr()` の開始が 1 より小さいと、gawk は開始を 1 として扱う。開始が文字列の長さを超えるときと、長さが負のときは、空文字列になる。

```console
$ gawk 'BEGIN { print substr("hello", 0, 2) "|" substr("hello", -1) "|" substr("hello", 10) "|" substr("hello", 2, -1) "|" }'
he|hello|||
```

ロケールが UTF-8 のとき、`length()`、`substr()`、`index()` は、文字単位で動く。

```console
$ gawk 'BEGIN { print length("日本語"), substr("日本語テキスト", 2, 3), index("日本語", "語") }'
3 本語テ 3
```

## 数値の関数

`int()`（切り捨て）、`sqrt()`、`exp()`、`log()`、`sin()`、`cos()`、`atan2()`、`rand()`、`srand()` が使える。

```console
$ gawk 'BEGIN { print int(-3.7), int("4.9x"), sqrt(16), atan2(0, -1) }'
-3 4 4 3.14159
```

`rand()` は 0 以上 1 未満の乱数を返す。`srand(種)` で種を決めると、同じ列の乱数が再現される。`srand()` の返り値は直前の種である。

```console
$ gawk 'BEGIN { srand(1); a = rand(); srand(1); b = rand(); print (a == b); print srand(5), srand() }'
1
1 5
```

## 時間の関数

`systime()` は、1970 年 1 月 1 日 0 時（UTC）からの秒数を返す。`mktime()` は日時の文字列を秒数に、`strftime()` は秒数を日時の文字列に変える。

```console
$ gawk 'BEGIN { t = mktime("2026 12 04 09 30 00"); print t; print strftime("%Y-%m-%d %H:%M:%S", t); print strftime("%a %b %e", t) }'
1796344200
2026-12-04 09:30:00
Fri Dec  4
```

`mktime()` の引数は `年 月 日 時 分 秒` を空白で区切った文字列で、ローカルのタイムゾーンで解釈される。`strftime()` の第 3 引数に 1 を渡すと、UTC で出力される。

```console
$ gawk 'BEGIN { print strftime("%Y-%m-%dT%H:%M:%S%z", 1796344200, 1) }'
2026-12-04T00:30:00+0000
$ gawk 'BEGIN { print strftime("%Y-%m-%d", mktime("2026 12 04 00 00 00") + 86400 * 30) }'
2027-01-03
```

日付の加算は秒数の足し算で行う。`strftime()` の書式を省いたときの既定は、`PROCINFO["strftime"]` に入っている。

```console
$ gawk 'BEGIN { print PROCINFO["strftime"] }'
%a %b %e %H:%M:%S %Z %Y
```

## ビット演算の関数

`and()`、`or()`、`xor()`、`lshift()`、`rshift()`、`compl()` が使える。

```console
$ gawk 'BEGIN { print and(12, 10), or(12, 10), xor(12, 10), lshift(1, 4), rshift(256, 4) }'
8 14 6 16 16
```
