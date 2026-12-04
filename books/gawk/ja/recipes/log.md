# アクセスログを集計する

`access.log` から、ステータスコードごとの件数、よく呼ばれる URL、IP アドレスごとの転送量を知りたい。

## ステータスコードごとの件数

```console
$ gawk '{ n[$9]++ } END { PROCINFO["sorted_in"] = "@ind_num_asc"; for (s in n) print s, n[s] }' access.log
200 5
304 1
404 1
500 1
```

`$9` をキーにして数え、`@ind_num_asc` で、キーを数値の昇順に並べて出している。

## よく呼ばれる URL の上位

`$7` を数えて、件数の多い順に並べる。同じ件数のときは、URL の昇順にする。

```console
$ gawk '
  function cmp(i1, v1, i2, v2) { return v2 - v1 ? v2 - v1 : (i1 < i2 ? -1 : 1) }
  { n[$7]++ }
  END { PROCINFO["sorted_in"] = "cmp"; for (u in n) print n[u], u }
' access.log | head -3
2 /about.html
2 /api/login
2 /index.html
```

比較関数 `cmp` はまず件数（値）の差で比べ、同じなら URL（キー）で比べている。

## IP アドレスごとの転送量

```console
$ gawk '{ bytes[$1] += $10 } END { for (ip in bytes) printf "%-15s %6d\n", ip, bytes[ip] }' access.log | sort
192.0.2.10        5632
192.0.2.11       22528
192.0.2.12        5120
198.51.100.7       384
```

## エラー率

400 以上のステータスの割合を、全体に対する百分率で出す。

```console
$ gawk '$9 >= 400 { err++ } END { printf "%.1f%% (%d/%d)\n", err / NR * 100, err, NR }' access.log
25.0% (2/8)
```

## 時刻の列を日時に変える

ログの時刻 `[04/Dec/2026:09:00:01 +0900]` は、`mktime()` が読める形ではない。`split()` で分けてから、月の名前を数に直して、`mktime()` に渡す。

```console
$ gawk '
  BEGIN { split("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec", m, " "); for (i = 1; i <= 12; i++) mon[m[i]] = i }
  { split($4, t, /[\[\/: ]/); ts = mktime(t[4] " " mon[t[3]] " " t[2] " " t[5] " " t[6] " " t[7]); print strftime("%Y-%m-%d %H:%M:%S", ts), $7 }
' access.log | head -3
2026-12-04 09:00:01 /index.html
2026-12-04 09:00:04 /about.html
2026-12-04 09:01:13 /missing.html
```

`mktime()` は、ローカルのタイムゾーンで解釈するので、この例はログの `+0900` と同じタイムゾーンの環境で動かした。`split($4, t, /[\[\/: ]/)` は、`[`、`/`、`:`、空白のどれかで区切る。先頭の `[` の手前の空文字列が `t[1]` になるので、日は `t[2]`、月は `t[3]`、年は `t[4]` である。
