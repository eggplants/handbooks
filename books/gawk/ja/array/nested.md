# 配列の配列

地域ごとに、品目ごとの売上を持ちたい。前のページの `a["east", "pen"]` では、キーが一つの文字列にまとめられる。gawk は配列の要素に配列を入れる「配列の配列」を持っている。

```console
$ gawk -F, 'NR > 1 { qty[$2][$3] += $4 } END { for (r in qty) for (i in qty[r]) print r, i, qty[r][i] }' sales.csv | sort
east note 3
east pen 12
west ink 1
west note 7
west pen 5
```

`qty[$2][$3]` は、添字を `[ ]` で重ねて書く。`qty[r]` は配列で、`for (i in qty[r])` で内側の配列を回せる。

## `SUBSEP` との違い

| 書き方 | キーの扱い | 取り出し方 |
|---|---|---|
| `a[x, y]` | `x` と `y` を `SUBSEP` でつないだ 1 個の文字列 | `split(k, p, SUBSEP)` で分ける |
| `a[x][y]` | `a[x]` が配列で、その中の `y` | `for (j in a[x])` |

`a[x]` の内側だけを回したり、要素数を数えたり（`length(a[x])`）するときは、配列の配列が扱いやすい。

## 配列かどうかを調べる: `isarray()` と `typeof()`

要素が配列か値かは、`isarray()` や `typeof()` で調べられる。

```console
$ gawk 'BEGIN { a["x"][1] = "p"; a["x"][2] = "q"; print isarray(a["x"]), length(a["x"]); print typeof(x), typeof(1), typeof("s"), typeof(a) }'
1 2
untyped number string array
```

**一度スカラーとして使った変数は、配列として使えない**。逆も同じで、gawk は致命的エラーで止まる。

```console
$ gawk 'BEGIN { a = 1; a[1] = 2 }'
gawk: cmd. line:1: fatal: attempt to use scalar `a' as an array
```
