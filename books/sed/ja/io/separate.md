# `-s`: ファイルごとに処理する

複数のファイルを渡すと、sed は、それらを 1 本の長い入力として読む。`-s`（`--separate`）を付けると、ファイルを別々のものとして扱う。

![-s なしでは 2 つのファイルが 1 本につながり、-s ありではファイルごとに行番号が振り直される](../images/separate.svg)

違いは次の 4 点にある。

- 行番号はファイルごとに 1 から数え直される。
- `$` はファイルごとの最後の行を指す。
- 範囲指定（`/start/,/end/`）は、ファイルの境目をまたがない。
- `R` で読むファイルは、ファイルが変わるたびに先頭へ戻る。

```console
$ sed -n '1p' fruits.txt hello.txt
apple
$ sed -s -n '1p' fruits.txt hello.txt
apple
hello world
$ sed -s -n '$p' fruits.txt hello.txt
grape
goodbye world
```

`-i` は `-s` を含んでいる。ファイルを書き換えるときは、1 つずつのファイルが独立しているほうが自然だからである。

## 範囲がファイルをまたがない

最初のファイルで始まった範囲が、終わりに出会わなければ、`-s` なしでは次のファイルまで続く。`-s` を付けると、そこで終わる。

```console
$ sed -n '/cherry/,/hello/p' fruits.txt hello.txt
cherry
date
elderberry
fig
grape
hello world
$ sed -s -n '/cherry/,/hello/p' fruits.txt hello.txt
cherry
date
elderberry
fig
grape
```

## ファイルごとの行数を数える

`-s` と `$=` で、ファイルごとの行数を出せる。`F` でファイル名も出すと、`wc -l` に近い出力になる。

```console
$ sed -s -n '$=' fruits.txt hello.txt
7
3
$ sed -s -n '$F;$=' fruits.txt hello.txt
fruits.txt
7
hello.txt
3
```
