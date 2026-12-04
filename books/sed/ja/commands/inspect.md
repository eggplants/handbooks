# `=` / `l` / `F`: 行番号と見えない文字を調べる

## `=`: 行番号を出力する

`=` は現在の行番号を、独立した行として出力する。

```console
$ sed -n '/an/=' fruits.txt
2
```

`$=` で、行数を数えられる。

```console
$ sed -n '$=' fruits.txt
7
```

## `l`: 見えない文字を見える形にして出力する

`l` はパターン空間のタブなどを `\t` のような記号に直し、行末に `$` を付けて出力する。見えない文字を調べるときに使う。

```console
$ printf 'tab\there\\ \001 é\n' | sed -n l
tab\there\\ \001 \303\251$
```

タブは `\t`、バックスラッシュは `\\`、制御文字や、ASCII ではない文字は、8 進数のバイト値（`\001`、é の UTF-8 は `\303\251`）で表される。行末には `$` が付く。長い行は折り返され、行末に `\` が付く。

```console
$ echo 'this is a rather long line of text to wrap somewhere' | sed -n 'l 20'
this is a rather lo\
ng line of text to \
wrap somewhere$
$ echo 'this is a rather long line of text to wrap somewhere' | sed -n -l 20 l
this is a rather lo\
ng line of text to \
wrap somewhere$
```

折り返す長さは `l` のあとの数字か、`-l` オプションで決める。何も指定しなければ 70 で、0 を指定すると折り返さない。

## `F`: ファイル名を出力する

`F` は現在読んでいる入力のファイル名を出力する。標準入力のときは `-` と出力する。

```console
$ sed -n '1F' fruits.txt hello.txt
fruits.txt
$ sed -s -n '1F' fruits.txt hello.txt
fruits.txt
hello.txt
$ echo x | sed -n F
-
```

最初の例で、`hello.txt` の 1 行目が出ないのは、2 つのファイルが続いた 1 つの入力として扱われるからである。ファイルごとに処理するには `-s` を付ける。

## `z`: パターン空間を空にする

`z` はパターン空間を空にする。

```console
$ echo foo | sed 'z'

$ echo foo | sed 'z;s/^/new/'
new
```

## `e`: コマンドを実行する

`e` はパターン空間をシェルのコマンドとして実行し、その出力でパターン空間を置き換える。`e コマンド` の形で書くと、そのコマンドを実行して、その出力を現在の行の前に出力する。

```console
$ echo 'echo hi' | sed 'e'
hi
$ echo x | sed 'e echo before'
before
x
```

外部のコマンドを実行するので、入力が信頼できない場合は使わない。`--sandbox` で禁止できる。
