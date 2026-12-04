# `getline`: プログラムの中から入力を読む

入力を読み進める流れとは別に、別のファイルの 1 行や、コマンドの出力を、プログラムの途中で読みたいことがある。たとえば、設定ファイルを `BEGIN` で読む、`date` の出力を変数に取る、といった場合である。それを可能にするのが `getline` である。

![`getline` の形は、読む元（ファイル、コマンド、ふだんの入力）と、結果の行き先（`$0` か変数）で決まる](../images/getline.svg)

## 形と、変わるもの

| 書き方 | 読む元 | 結果が入る場所 | 一緒に更新されるもの |
|---|---|---|---|
| `getline` | 今読んでいる入力 | `$0` | `NF`、`NR`、`FNR` |
| `getline 変数` | 今読んでいる入力 | 変数 | `NR`、`FNR` |
| `getline < "ファイル"` | ファイル | `$0` | `NF` |
| `getline 変数 < "ファイル"` | ファイル | 変数 | なし |
| <code>"コマンド" &#124; getline</code> | コマンドの出力 | `$0` | `NF` |
| <code>"コマンド" &#124; getline 変数</code> | コマンドの出力 | 変数 | なし |

`getline` は、成功すれば 1、ファイルの終わりなら 0、エラーなら -1 を返す。どの形でも、区切りに合った文字列は `RT` に入る。

```console
$ gawk 'NR == 1 { getline; print "after getline:", $0, NR }' staff.txt
after getline: bob 3.75 0 2
$ gawk 'NR == 1 { getline x; print "x=" x ", $0=" $0, NR }' staff.txt
x=bob 3.75 0, $0=alice 4.00 10 2
```

## ファイルを全部読む

別のファイルを最後まで読むときは、`getline` が 0 を返すまで繰り返す。判定に括弧が要る。

```console
$ gawk 'BEGIN { while ((getline line < "staff.txt") > 0) n++; print n }'
5
```

```console
$ gawk 'BEGIN { print (getline line < "nofile.txt") }'
-1
```

**`while (getline line < "staff.txt")` と書くと、ファイルがないときに無限ループになる**。存在しないファイルを読むと、`getline` は -1 を返し、-1 は真として扱われるからである。必ず `> 0` で比べる。

## コマンドの出力を読む

`コマンド | getline` は、シェルでコマンドを実行して、その出力を 1 行ずつ読む。

```console
$ gawk 'BEGIN { "date +%Y" | getline year; print year }'
2026
```

同じコマンド文字列で 2 回読むと、2 回目は続きを読む。コマンドを最初から実行し直したいときは、`close()` で閉じる。

```console
$ gawk 'BEGIN { cmd = "echo hi; echo there"; cmd | getline a; cmd | getline b; print a, b; close(cmd) }'
hi there
```
