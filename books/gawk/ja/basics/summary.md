# `BEGIN` / `END`: 集計の最初の一歩

残業をしている人が何人いて、残業代の合計はいくらか。一行ずつ見ていく処理では、その答えが出るのは最後の行を読み終えたあとである。awk では、そのための特別なパターンが `BEGIN` と `END` である。

![`BEGIN` は入力を読む前に一度、`END` は読み終えたあとに一度だけ実行される](../images/begin-end.svg)

## `END`: 読み終えてから出力する

`END` のアクションはすべての入力を読み終えたあとに一度だけ実行される。途中の行ごとの処理で変数に値をためておき、`END` で出力すれば、集計になる。

```console
$ gawk '$3 > 0 { n++; total += $3 * $2 * 1.25 } END { print n, "人が残業した。残業代は", total }' staff.txt
3 人が残業した。残業代は 248.75
```

`n` と `total` は宣言も初期化もしていない。gawk の変数は最初に使った時点で、数値としては 0、文字列としては空文字列として扱われる。そのため、`n++` や `total += …` を、そのまま書ける。

## `BEGIN`: 読む前に準備する

`BEGIN` のアクションは最初の行を読む前に一度だけ実行される。出力の見出しを出したり、区切りを設定したりするのに使う。

```console
$ gawk 'BEGIN { OFS = "," } { print $1, $2, $3 }' staff.txt
alice,4.00,10
bob,3.75,0
carol,4.50,22
dave,4.00,0
erin,5.00,12
```

`BEGIN` だけのプログラムは入力を読まずに終わる。計算の確認や、環境変数の表示に便利である。

```console
$ gawk 'BEGIN { print 2 ^ 10, 7 / 2, int(7 / 2) }'
1024 3.5 3
$ gawk 'BEGIN { print ENVIRON["HOME"] }'
/home/alice
```

`BEGIN` と `END` の両方を使うと、見出しと集計を一度に書ける。

```console
$ gawk '
  BEGIN { printf "%-6s %6s\n", "name", "pay" }
  { printf "%-6s %6.2f\n", $1, $2 * 40 ; sum += $2 * 40 }
  END { printf "%-6s %6.2f\n", "total", sum }
' staff.txt
name      pay
alice  160.00
bob    150.00
carol  180.00
dave   160.00
erin   200.00
total  850.00
```

`printf` の書式は[「`print` / `printf`: 書式を決めて出力する」](../output/printf.md)で説明する。

## `END` の中で最後の行を使う

`END` のアクションの中では、最後に読んだレコードが `$0` に残っている。`NR` は、読んだ行の総数になる。

```console
$ gawk 'END { print NR, $0 }' staff.txt
5 erin 5.00 12
```

## 注意: `BEGIN` だけのプログラムは入力を待たない

`BEGIN` だけで `getline` などを使わないプログラムは、入力ファイルを渡さなくても、標準入力を待たずに終わる。`END` が一つでもあるプログラムは、入力を読み切る必要があるので、ファイルを渡さないと標準入力を待つ。

```console
$ gawk 'BEGIN { print "start" }'
start
$ gawk 'BEGIN { print "start" } END { print NR }' < /dev/null
start
0
```
