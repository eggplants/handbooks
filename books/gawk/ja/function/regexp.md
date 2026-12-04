# `match` / `gensub` / `patsplit`: 正規表現の結果を取り出す

ログの日付 `2026-12-04` を `04/12/2026` に並べ替えたい。文字列の一部を置き換える `sub()` は、合致した全体を `&` で使い回せるだけで、括弧でくくった部分は使い回せない。取り出す、並べ替える、といった処理は、gawk が持つ `match()` の第 3 引数と `gensub()` で書く。

## `sub()` / `gsub()`: 置換する

`sub(正規表現, 置換, 対象)` は最初の一つを、`gsub()` はすべてを置き換え、置き換えた数を返す。対象を省くと `$0` が使われる。置換の中の `&` は合致した文字列になる。

```console
$ gawk 'BEGIN { s = "foo bar foo"; n = sub(/foo/, "[&]", s); print n, s; m = gsub(/foo/, "X", s); print m, s }'
1 [foo] bar foo
2 [X] bar X
```

`&` をそのまま書きたいときは、`\\&` と書く。

```console
$ gawk 'BEGIN { s = "a.b"; gsub(/\./, "\\&", s); print s }'
a&b
```

## `match()`: 位置と、部分の取り出し

`match(文字列, 正規表現)` は、最初に合致した位置を返し、`RSTART`（位置）と `RLENGTH`（長さ）を設定する。合致しなければ 0 を返し、`RLENGTH` は -1 になる。

```console
$ gawk 'BEGIN { print match("foobar", /o+/), RSTART, RLENGTH; print match("x", /y/), RSTART, RLENGTH }'
2 2 2
0 0 -1
```

第 3 引数に配列を渡すと、括弧でくくった部分が、順に `配列[1]`、`配列[2]` に入る。`配列[0]` は合致した全体である。

```console
$ gawk 'BEGIN { print match("xxabc", /(a)(b)(c)/, m), m[0], m[1], m[3], m[1, "start"] }'
3 abc a c 3
```

`配列[n, "start"]` と `配列[n, "length"]` で、各部分の位置と長さも分かる。

## `gensub()`: 部分を使い回して置換する

`gensub(正規表現, 置換, どれを, 対象)` は、結果の文字列を返し、元の対象は書き換えない。置換の中の `\\1`、`\\2` は、括弧でくくった部分になる。「どれを」には `"g"`（すべて）か、何番目の合致かを数で渡す。

```console
$ echo "2026-12-04" | gawk '{ print gensub(/([0-9]+)-([0-9]+)-([0-9]+)/, "\\3/\\2/\\1", 1) }'
04/12/2026
$ gawk 'BEGIN { print gensub(/(a+)(b+)/, "\\2\\1", "g", "aabb abab"); print gensub(/o/, "0", 2, "foo boo") }'
bbaa baba
fo0 boo
```

対象を省くと、`$0` に適用される。

## `patsplit()`: 区切りではなく、形で分ける

`patsplit(文字列, 配列, 正規表現, 区切りの配列)` は、`FPAT` と同じように、フィールドの形で分ける。合致した部分が配列に入り、その間の文字列は 4 番目の引数の配列に入る。

```console
$ gawk 'BEGIN { print patsplit("a1b22c", parts, /[0-9]+/, seps); print parts[1], parts[2], seps[0] "|" seps[1] "|" seps[2] }'
2
1 22 a|b|c
```
