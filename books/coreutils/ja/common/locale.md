# ロケールと照合順序

同じ `sort` に同じファイルを渡して、マシンによって並びが違う。この現象の原因はたいてい環境変数のロケールである。

```console
$ sort w.txt | tr '\n' ' '
1 A B _ a b 
$ LC_ALL=en_US.UTF-8 sort w.txt | tr '\n' ' '
_ 1 a A b B 
$ LC_ALL=C sort w.txt | tr '\n' ' '
1 A B _ a b 
```

ロケールは文字の並べ方、大文字と小文字の関係、文字の幅、数や日付の書き方を決める設定である。ロケールは `LC_ALL`、`LC_COLLATE` や `LC_CTYPE` のような分類ごとの変数、`LANG` の順に優先して決まる。`C` ロケールは文字コードの数値の順（バイト順）に並べる。`en_US.UTF-8` は同じ文字の大文字と小文字を隣り合わせに置く。

![C ロケールと en_US ロケールでの sort の並び](../images/locale-sort.svg)

## スクリプトでは `LC_ALL=C` を付ける

**結果がロケールで変わると、スクリプトが環境によって違う動きをする。** バイト順で決まった結果がほしいときは、コマンドの前に `LC_ALL=C` を置く。`sort`、`join`、`comm`、`uniq` のように、並びや照合に関わるコマンドが対象になる。

```console
$ LC_ALL=C comm x.txt y.sorted
	B
a
b
		c
	d
$ LC_ALL=en_US.UTF-8 comm x.txt y.sorted
a
b
	B
		c
	d
```

`comm` は並べ替え済みの二つのファイルを突き合わせて、1 列目に 1 つ目のファイルにだけある行、2 列目に 2 つ目のファイルにだけある行、3 列目に両方にある行を出す。上の例で両方にあるのは `c` で、3 列目に出る。同じ入力でも、`LC_ALL=C` では大文字の `B` が `a` より先に、`en_US.UTF-8` では `b` の後ろに出る。`comm` や `join` を使う前の `sort` も、同じロケールで実行して、並びをそろえる。

## 文字数とバイト数

```console
$ printf 'é\n' | LC_ALL=C wc -m
3
$ printf 'é\n' | LC_ALL=C.UTF-8 wc -m
2
$ printf 'é\n' | wc -c
3
```

`printf 'é\n'` は`é` が 2 バイト、改行が 1 バイトである。`wc -m` はロケールが UTF-8 でないと、文字をバイトで数えて 3 を出す。UTF-8 のロケールでは文字で数えて 2 を出す。`wc -c` はロケールに関係なく、常にバイト数を出す。

使えるロケールは `locale -a` で調べる。

```console
$ locale -a | tr '\n' ' '
C C.utf8 POSIX en_US.utf8 ja_JP.utf8 
```

## uutils では

ロケールを指定したときの並びは、GNU と uutils で一致しないことがある。`ja_JP.UTF-8` で試すと、GNU は `C` と同じバイト順に並べる。`sort --debug` はどの照合規則で並べたかを最初に出し、GNU は `C.UTF-8` を名乗る。

```console
$ LC_ALL=ja_JP.UTF-8 sort w.txt | tr '\n' ' '
1 A B _ a b 
$ sort --debug w.txt 2>&1 | head -n 1
sort: text ordering performed using ‘C.UTF-8’ sorting rules
```

uutils は、同じ `ja_JP.UTF-8` で `en_US.UTF-8` と同じ並びになり、照合規則は `und.UTF-8` を名乗る。

```console
$ LC_ALL=ja_JP.UTF-8 sort w.txt | tr '\n' ' '
_ 1 a A b B 
$ LC_ALL=en_US.UTF-8 sort w.txt | tr '\n' ' '
_ 1 a A b B 
$ sort --debug w.txt 2>&1 | head -n 1
sort: text ordering performed using ‘und.UTF-8’ sorting rules
```
