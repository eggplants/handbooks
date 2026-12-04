# `-i inplace`: ファイルを書き換える

設定ファイルの値を、一括で書き換えたい。awk は標準出力へ結果を出すだけで、元のファイルを書き換えない。`sed -i` のように、元のファイルを置き換えたいときは、同梱の `inplace` 拡張を使う。

## ファイルを書き換える

`-i inplace`（`--include inplace`）を付けると、`print` の出力が、いま読んでいるファイルに書き込まれる。

```console
$ gawk -i inplace '{ sub(/dev/, "development") } 1' members.tsv
$ cat members.tsv
name	dept	age
alice	development	31
bob	ops	45
carol	development	28
dave	sales	39
```

`1` は、真になるパターンなので、アクションを省いた `print` が実行される。ファイルに残るのは `print` した行だけなので、消したい行は、`print` を実行しなければよい。

## `inplace::suffix`: バックアップを残す

変数 `inplace::suffix` に拡張子を渡すと、元のファイルがその名前で残される。

```console
$ gawk -i inplace -v inplace::suffix=.bak '{ print NR ": " $0 }' staff.txt
$ ls staff*
staff.txt
staff.txt.bak
$ head -2 staff.txt staff.txt.bak
==> staff.txt <==
1: alice 4.00 10
2: bob 3.75 0

==> staff.txt.bak <==
alice 4.00 10
bob 3.75 0
```

## `BEGINFILE` で、ファイルの先頭に行を足す

`BEGINFILE` の中の `print` もファイルへ書き込まれる。先頭に見出しを足せる。

```console
$ gawk -i inplace 'BEGINFILE { print "# processed" } { print }' dup.txt
$ head -3 dup.txt
# processed
apple
banana
```

## 注意: 実行する前に、結果を確かめる

`-i inplace` は、元のファイルを書き換える。プログラムの誤りで、中身が壊れても、戻せない。まず `-i inplace` を付けずに実行して、出力を確かめるか、`inplace::suffix` でバックアップを残す。
