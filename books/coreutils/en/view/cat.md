# `cat` / `tac` / `nl`: print whole files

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

`cat` prints several files one after another, in argument order. `-n` adds line numbers, and `-A` shows invisible characters: a tab appears as `^I` and the end of a line as `$`. This helps when you want to check the tab at the start of a `Makefile` line.

## `-s`: squeeze consecutive blank lines

```console
$ cat -s gaps.txt
a

b
$ cat -sn gaps.txt
     1	a
     2	
     3	b
```

`-s` squeezes consecutive blank lines into one. `-b` does not number blank lines.

## `tac`: print lines in reverse order

`tac` is `cat` spelled backward, and it prints lines in reverse order.

```console
$ tac proj/Makefile
	cc -o app src/main.c src/util.c
all:
$ tac access.log | head -n 2
192.0.2.11 - - [03/Nov/2026:09:25:27 +0000] "GET /missing.html HTTP/1.1" 404 196
192.0.2.10 - - [03/Nov/2026:09:24:50 +0000] "GET /css/site.css HTTP/1.1" 304 0
```

Use it on a log when you want to see the newest lines first, as in `tac access.log | head`.

## `nl`: control line numbering in detail

`cat -n` gives no control over the number format. With `nl`, you can choose which lines get numbers (`-b`), the format (`-n`), the width (`-w`), and the separator (`-s`).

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

By default, `nl` does not number blank lines. `-ba` numbers all lines.

## In uutils

The examples listed here produce the same output in uutils as in GNU.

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
