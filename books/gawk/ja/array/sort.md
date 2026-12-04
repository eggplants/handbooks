# `PROCINFO["sorted_in"]` / `asort` / `asorti`: 並べ替える

件数の多い順にランキングを出したい。配列を `for (k in a)` で回すだけでは、順番が決まらない。gawk は配列を回す順番を指定する方法と、配列そのものを並べ替える関数を持っている。

## `PROCINFO["sorted_in"]`: 回す順番を決める

`for (k in a)` の前に、`PROCINFO["sorted_in"]` へ並べ方を代入すると、その順で回る。

```console
$ gawk 'BEGIN { PROCINFO["sorted_in"] = "@ind_str_asc"; n = split("pear apple fig", w); for (i = 1; i <= n; i++) c[w[i]] = length(w[i]); for (k in c) print k, c[k] }'
apple 5
fig 3
pear 4
$ gawk 'BEGIN { PROCINFO["sorted_in"] = "@val_num_desc"; c["a"] = 3; c["b"] = 10; c["c"] = 7; for (k in c) print k, c[k] }'
b 10
c 7
a 3
```

指定できる値の主なものは、次のとおりである。

| 値 | 並べ方 |
|---|---|
| `@ind_str_asc`、`@ind_str_desc` | キーを文字列として昇順、降順 |
| `@ind_num_asc`、`@ind_num_desc` | キーを数値として昇順、降順 |
| `@val_str_asc`、`@val_str_desc` | 値を文字列として昇順、降順 |
| `@val_num_asc`、`@val_num_desc` | 値を数値として昇順、降順 |
| `@unsorted` | 並べ替えない（既定） |

## 比較関数を自分で書く

並べ方を自分で決めるには、関数の名前を `PROCINFO["sorted_in"]` に代入する。関数は二つの要素のキーと値（`i1, v1, i2, v2`）を受け取り、前に置くなら負、あとに置くなら正、同じなら 0 を返す。

```console
$ gawk 'function byLen(i1, v1, i2, v2) { return length(v1) - length(v2) } BEGIN { a[1] = "ccc"; a[2] = "a"; a[3] = "bb"; PROCINFO["sorted_in"] = "byLen"; for (i in a) print a[i] }'
a
bb
ccc
```

## 件数の多い順に出す

IP アドレスごとの件数を、多い順に並べる例である。

```console
$ gawk '{ count[$1]++ } END { PROCINFO["sorted_in"] = "@val_num_desc"; for (ip in count) print count[ip], ip }' access.log
3 192.0.2.10
2 198.51.100.7
2 192.0.2.11
1 192.0.2.12
```

件数が同じものの順番は決まっていない。決めたいときは、比較関数で第二のキーも比べる。

## `asort()` / `asorti()`: 配列を並べ替える

`asort(配列)` は、配列の値を昇順に並べ替えて、添字を 1 から振り直す。`asorti(配列, 出力先)` は、キーを並べ替えて、出力先の配列に入れる。どちらも要素の数を返す。

```console
$ gawk 'BEGIN { n = split("c a b", x); asort(x); for (i = 1; i <= n; i++) printf "%s ", x[i]; print ""; y["z"] = 1; y["m"] = 2; m = asorti(y, z); for (i = 1; i <= m; i++) printf "%s ", z[i]; print "" }'
a b c 
m z 
```

`asort(配列)` は、元の配列を書き換える。元の配列を残したいときは、`asort(元, 結果)` の形で、並べ替えた結果を別の配列に入れる。
