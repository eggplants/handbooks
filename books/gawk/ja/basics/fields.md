# レコードとフィールド: 行と列を `$1` や `NF` で扱う

`staff.txt` は、名前、時給、残業時間を空白で区切った表である。2 列目と 3 列目を掛け合わせたい。そのためには、行を列に分ける仕組みを知る必要がある。

```console
$ cat staff.txt
alice 4.00 10
bob 3.75 0
carol 4.50 22
dave 4.00 0
erin 5.00 12
```

gawk は入力を「レコード」に分け、レコードを「フィールド」に分ける。既定では、改行がレコードの区切りで、空白やタブの連続がフィールドの区切りである。つまり、レコードは行、フィールドは列にあたる。

## `$0`、`$1`、`$NF`

行全体は `$0`、1 列目は `$1`、2 列目は `$2` と書く。フィールドの数は組み込み変数 `NF` に入り、最後の列は `$NF` で取り出せる。

```console
$ gawk '{ print $1, $NF }' staff.txt
alice 10
bob 0
carol 22
dave 0
erin 12
$ gawk '{ print NF, $(NF - 1) }' staff.txt
3 4.00
3 3.75
3 4.50
3 4.00
3 5.00
```

`$` の後ろには式を置ける。`$(NF - 1)` は、最後から一つ前の列である。`$NF - 1` と書くと、`$NF` の値から 1 を引く式になるので、かっこが要る。

## `NR`: 行の番号

読み込んだレコードの通し番号は `NR` に入る。行の番号を付けたり、見出し行を飛ばしたりするのに使う。

```console
$ gawk '{ print NR ": " $1 }' staff.txt
1: alice
2: bob
3: carol
4: dave
5: erin
$ gawk 'NR >= 2 && NR <= 3' staff.txt
bob 3.75 0
carol 4.50 22
```

## `print` の `,` と空白

`print $1, $2` のようにカンマで区切ると、出力では引数のあいだに出力フィールド区切り `OFS`（既定は空白一つ）が入る。カンマを書かずに `print $1 $2` と並べると、二つの値がそのままつながる。

```console
$ gawk 'NR == 1 { print $1, $2; print $1 $2 }' staff.txt
alice 4.00
alice4.00
```

## `-F`: 区切りを変える

フィールドの区切りは `-F` で変える。`members.tsv` はタブで区切られている。

```console
$ gawk -F'\t' 'NR > 1 { print $1, $3 }' members.tsv
alice 31
bob 45
carol 28
dave 39
$ gawk -F, 'NR > 1 { print $2, $4 * $5 }' sales.csv
east 1200
west 600
east 900
west 2100
east 240
west 800
```

`-F,` は、カンマ 1 個を区切りにする。`quoted.csv` のように、引用符でくくった中にカンマを含む CSV は、この方法では正しく分けられない。そのためには `--csv` を使う。[「`--csv` / `FPAT` / `FIELDWIDTHS`: CSV と固定幅を読む」](../input/csv.md)で説明する。
