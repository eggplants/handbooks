# 連想配列: `in` と `delete`

アクセスログの IP アドレスごとに、リクエストの件数を数えたい。IP アドレスをキーにした配列を用意して、行ごとに該当する要素を一つ増やせばよい。

```console
$ gawk '{ count[$1]++ } END { for (ip in count) print ip, count[ip] }' access.log | sort
192.0.2.10 3
192.0.2.11 2
192.0.2.12 1
198.51.100.7 2
```

`count[$1]++` は、要素がまだなければ作って 0 とみなし、1 を足す。`for (キー in 配列)` は、配列のすべてのキーを一つずつ取り出す。

**`for (キー in 配列)` が取り出す順番は、保証されない**。要素を入れた順番や、gawk のバージョンによって、変わることがある。順番に意味があるときは、`sort` に渡すか、次のページの `PROCINFO["sorted_in"]` を使う。

## 要素の有無を調べる: `in`

`(キー in 配列)` は、そのキーの要素があるかを真か偽で返す。要素は作らない。

一方で、`配列[キー]` と書くだけで、要素がなければ空の要素が作られる。存在を調べるつもりで参照すると、配列が増える。

```console
$ gawk 'BEGIN { if ("x" in a) print "yes"; else print "no"; print length(a); if (a["x"] == "") print "empty"; print length(a), ("x" in a) }'
no
0
empty
1 1
```

## 要素を消す: `delete`

`delete 配列[キー]` は、要素を一つ消す。`delete 配列` は、全要素を消す。`length(配列)` で、要素の数を数えられる。

```console
$ gawk 'BEGIN { a[1]; a[2]; delete a[1]; print length(a); delete a; print length(a) }'
1
0
```

## 重複を取り除く

行をキーにして、すでに見た行かを覚えておけば、順番を保ったまま重複を除ける。

```console
$ gawk '!seen[$0]++' dup.txt
apple
banana
cherry
```

`seen[$0]++` は、増やす前の値を返す。初めて見る行は 0（偽）なので、`!` で真になって出力される。2 回目からは 1 以上（真）になり、出力されない。

## 複数の添字: `SUBSEP`

添字はカンマで並べて複数にできる。内部では各添字を `SUBSEP`（既定は制御文字）でつないだ 1 個の文字列として扱われる。取り出すには、`split()` で分ける。

```console
$ gawk 'BEGIN { a["east", "pen"] = 3; for (k in a) { split(k, p, SUBSEP); print p[1], p[2], a[k] }; print (("east", "pen") in a) }'
east pen 3
1
```

`sales.csv` を、地域と品目の組ごとに集計する例である。

```console
$ gawk -F, 'NR > 1 { qty[$2, $3] += $4 } END { for (k in qty) { split(k, p, SUBSEP); print p[1], p[2], qty[k] } }' sales.csv | sort
east note 3
east pen 12
west ink 1
west note 7
west pen 5
```

## 文字列から配列を作る: `split()`

`split(文字列, 配列, 区切り)` は、文字列を区切りで分けて配列に入れ、要素の数を返す。配列の添字は 1 から始まる。

```console
$ gawk 'BEGIN { n = split("2026-12-04", d, "-"); print n, d[1], d[2], d[3] }'
3 2026 12 04
```

区切りを省くと、`FS` が使われる。区切りに空文字列の `""` を渡すと、1 文字ずつに分かれる。
