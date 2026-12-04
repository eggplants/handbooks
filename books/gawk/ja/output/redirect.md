# リダイレクトとパイプ: `close()` で閉じる

ログを、成功したものと失敗したものに分けて別のファイルに保存したい。`print` に `>` を付ければ、シェルと同じ感覚で行き先を選べる。

## ファイルへ書く: `>` と `>>`

```console
$ gawk '$9 == 200 { print $7 > "ok.txt" } $9 != 200 { print $7 > "ng.txt" }' access.log
$ cat ng.txt
/missing.html
/api/login
/about.html
```

**`>` は、ファイルを最初に開くときだけ中身を空にする**。シェルのように、`print` のたびに上書きされるわけではない。同じプログラムの中で同じファイルに何度 `print >` しても、書いた分が追記されていく。続きに追記するときは `>>` を使う。

```console
$ gawk 'BEGIN { print "a" > "t.txt"; print "b" > "t.txt"; close("t.txt"); print "c" >> "t.txt"; close("t.txt"); while ((getline l < "t.txt") > 0) print "read:", l }'
read: a
read: b
read: c
```

書いたファイルを、同じプログラムの中で読み直すときは、`close()` で閉じてから読む。閉じる前は、書いた内容がまだファイルに届いていないことがある。

## コマンドへ渡す: `|`

`print | "コマンド"` は、出力をコマンドの標準入力に渡す。同じコマンド文字列に出力した行は、一つのコマンドに集まる。

```console
$ gawk '{ print $1 | "sort -u" }' access.log
192.0.2.10
192.0.2.11
192.0.2.12
198.51.100.7
```

## `close()`: コマンドの終わりを待つ

コマンドは、gawk が終わるか、`close()` を呼んだときに終わる。標準出力をパイプやファイルにつないでいると、`print` した内容は、バッファにたまって、gawk が終わるときにまとめて出る。そのため、コマンドの出力と自分の出力の前後が、思った順にならないことがある。

```console
$ gawk '{ print $1 | "sort -u" } END { print "== unique ips ==" }' access.log
192.0.2.10
192.0.2.11
192.0.2.12
198.51.100.7
== unique ips ==
```

見出しが `sort` の出力の後ろに出た。`close()` を呼べば、そこでコマンドを終わらせて、出力を出し切らせられる。

```console
$ gawk '{ print $1 | "sort -u" } END { close("sort -u"); print "== total ==", NR }' access.log
192.0.2.10
192.0.2.11
192.0.2.12
198.51.100.7
== total == 8
```

見出しを先に出したいときは、見出しを `BEGIN` で出す。

```console
$ gawk 'BEGIN { print "== unique ips ==" } { print $1 | "sort -u" }' access.log
== unique ips ==
192.0.2.10
192.0.2.11
192.0.2.12
198.51.100.7
```

`close()` は、閉じられたら 0 を返す。開いていなかった名前を渡すと -1 を返す。

```console
$ gawk 'BEGIN { print close("never-opened") }'
-1
```

## 標準エラー出力へ書く

`/dev/stderr` と `/dev/stdout` は、gawk が特別に扱うファイル名である。エラーメッセージは標準エラー出力に書く。

```console
$ gawk 'BEGIN { print "to stderr" > "/dev/stderr"; print "to stdout" }' 2>/dev/null
to stdout
```

ファイルに書けないと、致命的エラーで止まる。

```console
$ gawk 'BEGIN { print "a" > "/nonexistent/dir/x" }'; echo "終了ステータス: $?"
gawk: cmd. line:1: fatal: cannot redirect to `/nonexistent/dir/x': No such file or directory
終了ステータス: 2
```

## `exit`: 終了ステータスを決める

`exit 数` で、gawk の終了ステータスを決められる。`BEGIN` の中で `exit` しても、`END` のアクションは実行される。

```console
$ gawk 'BEGIN { exit 3 } END { print "END は実行される" }'; echo "終了ステータス: $?"
END は実行される
終了ステータス: 3
```
