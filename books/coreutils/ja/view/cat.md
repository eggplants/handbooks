# `cat` / `tac` / `nl`: 全体を出す

```console
$ cat proj/README.md proj/Makefile
# proj

A small sample project.
all:
	cc -o app src/main.c src/util.c
$ cat -n proj/Makefile
     1	all:
     2		cc -o app src/main.c src/util.c
$ cat -A proj/Makefile
all:$
^Icc -o app src/main.c src/util.c$
```

`cat` は複数のファイルを、引数の順に続けて出力する。`-n` は行番号、`-A` は見えない文字の表示で、タブが `^I`、行末が `$` と出る。`Makefile` の行頭のタブを確かめたいときに役立つ。

## `-s`: 連続する空行をまとめる

```console
$ cat -s gaps.txt
a

b
$ cat -sn gaps.txt
     1	a
     2	
     3	b
```

`-s` は連続する空行を 1 行にする。`-b` は空行に番号を付けない。

## `tac`: 行を逆順に出す

`tac` は `cat` を逆から読んだ名前で、行を逆順に出す。

```console
$ tac proj/Makefile
	cc -o app src/main.c src/util.c
all:
$ tac access.log | head -n 2
192.0.2.11 - - [03/Nov/2026:09:25:27 +0000] "GET /missing.html HTTP/1.1" 404 196
192.0.2.10 - - [03/Nov/2026:09:24:50 +0000] "GET /css/site.css HTTP/1.1" 304 0
```

新しい行から順に見たいログで、`tac access.log | head` のように使う。

## `nl`: 行番号を細かく制御する

`cat -n` は行番号の書式を決められない。`nl` は番号を付ける行の選び方（`-b`）、書式（`-n`）、幅（`-w`）、区切り（`-s`）を選べる。

```console
$ nl proj/Makefile
     1	all:
     2		cc -o app src/main.c src/util.c
$ nl -ba -n rz -w 3 -s ': ' proj/Makefile
001: all:
002: 	cc -o app src/main.c src/util.c
$ printf 'a\n\nb\n' | nl
     1	a
       
     2	b
$ printf 'a\n\nb\n' | nl -ba
     1	a
     2	
     3	b
```

`nl` は既定では空行に番号を付けない。`-ba` ですべての行に付ける。

## uutils では

ここに挙げた例は uutils でも GNU と同じ出力になる。

```console
$ cat -A proj/Makefile
all:$
^Icc -o app src/main.c src/util.c$
$ cat -sn gaps.txt
     1	a
     2	
     3	b
$ nl -ba -n rz -w 3 -s ': ' proj/Makefile
001: all:
002: 	cc -o app src/main.c src/util.c
$ tac proj/Makefile
	cc -o app src/main.c src/util.c
all:
```
