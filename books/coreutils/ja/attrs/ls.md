# `ls`: 一覧を表示する

```console
$ ls
access.log
hidden
proj
$ ls -a
.
..
.secret
access.log
hidden
proj
$ ls -A
.secret
access.log
hidden
proj
$ ls -F proj
Makefile
README.md
docs/
src/
$ ls -d proj/*
proj/Makefile
proj/README.md
proj/docs
proj/src
$ ls -R proj
proj:
Makefile
README.md
docs
src

proj/docs:
usage.txt

proj/src:
main.c
util.c
```

`-a` は`.` で始まる名前（隠しファイル）を `.` と `..` を含めて、`-A` は `.` と `..` を除いて出す。`-F` は種類を示す記号（ディレクトリは `/`、実行ファイルは `*`、リンクは `@`）を名前の後ろに付ける。`-d` はディレクトリの中身ではなく、その名前そのものを出す。`-R` は再帰する。

## `-l`: 詳しく出す

```console
$ ls -l proj
total 8
-rw-r--r-- 1 alice alice 38 Nov  2 12:30 Makefile
-rw-r--r-- 1 alice alice 32 Nov  1 10:00 README.md
drwxr-xr-x 2 alice alice 60 Nov  1 09:00 docs
drwxr-xr-x 2 alice alice 80 Nov  1 09:00 src
$ ls -lh access.log
-rw-r--r-- 1 alice alice 957 Nov  3 09:26 access.log
$ ls -ld proj
drwxr-xr-x 4 alice alice 120 Nov  1 09:00 proj
$ ls -ln access.log
-rw-r--r-- 1 1000 1000 957 Nov  3 09:26 access.log
$ ls -lS proj/src
total 8
-rw-r--r-- 1 alice alice 63 Nov  1 10:00 main.c
-rw-r--r-- 1 alice alice 40 Nov  2 12:30 util.c
$ ls -lt proj/src proj/docs
proj/docs:
total 4
-rw-r--r-- 1 alice alice 13 Nov  3 08:00 usage.txt

proj/src:
total 8
-rw-r--r-- 1 alice alice 40 Nov  2 12:30 util.c
-rw-r--r-- 1 alice alice 63 Nov  1 10:00 main.c
$ ls -ltr proj/src
total 8
-rw-r--r-- 1 alice alice 63 Nov  1 10:00 main.c
-rw-r--r-- 1 alice alice 40 Nov  2 12:30 util.c
$ ls -l --time-style=long-iso access.log
-rw-r--r-- 1 alice alice 957 2026-11-03 09:26 access.log
$ ls -l --time-style='+%Y-%m-%d %H:%M:%S' access.log
-rw-r--r-- 1 alice alice 957 2026-11-03 09:26:00 access.log
```

`-l` は種類と権限、リンク数、所有者、グループ、サイズ、更新時刻、名前を出す。`-h` はサイズを `K` や `M` で書く。`-n` は所有者を名前でなく番号で出す。並び順は、`-S` がサイズ順、`-t` が更新時刻の新しい順、`-r` が逆順である。`--time-style` で、時刻の形を指定する。

## `--sort` / `-X` / `-v`: 並べ方を変える

```console
$ ls
b.sh
f1.c
f10.txt
f2.txt
$ ls -v
b.sh
f1.c
f2.txt
f10.txt
$ ls -X
f1.c
b.sh
f10.txt
f2.txt
$ ls --sort=extension
f1.c
b.sh
f10.txt
f2.txt
$ ls -1 --group-directories-first ..
hidden
proj
sorted
access.log
$ cd ..
```

`-v` は数字を数として読んで並べる（`f2` が `f10` より前）。`-X` は拡張子で並べる。`--group-directories-first` はディレクトリを先頭にまとめる。

## 端末では列に、パイプでは 1 行ずつ

端末に出力するとき、`ls` は複数の列に並べる。パイプでつなぐと、1 行に 1 つずつになる。`-1` は端末でも 1 行ずつにし、`-C` はパイプでも列にする。

```console
$ ls -C proj
Makefile  README.md  docs  src
$ ls -x proj
Makefile  README.md  docs  src
$ ls -m proj
Makefile, README.md, docs, src
```

## `--color` / `dircolors`: 色を付ける

`--color=auto` を付けると、端末のときだけ、種類で色を付ける。色は環境変数 `LS_COLORS` で決まり、`dircolors` がその既定値を作る。

```console
$ dircolors | head -c 80; echo
dircolors: no SHELL environment variable, and no shell type option given
$ TERM=xterm ls --color=always -F proj | cat -v
Makefile
README.md
^[[0m^[[01;34mdocs^[[0m/
^[[01;34msrc^[[0m/
$ ls --color=always -F proj | cat -v
Makefile
README.md
docs/
src/
```

色の指定は `^[[01;34m` のようなエスケープシーケンスで、`cat -v` が見える形にしている。**GNU の `ls` は環境変数 `TERM` が知らない端末の名前（このコンテナの `dumb` など）で、`COLORTERM` も空のときは、`--color=always` を付けても色を付けない。** `TERM=xterm` を付けた 1 つ目の例はディレクトリを青で出す。

## uutils では

色以外は同じ出力になる。色については `TERM=dumb` のときも、uutils は `--color=always` に従って色を付ける。

```console
$ ls -l --time-style=long-iso access.log
-rw-r--r-- 1 alice alice 957 2026-11-03 09:26 access.log
$ ls -lS proj/src
total 8
-rw-r--r-- 1 alice alice 63 Nov  1 10:00 main.c
-rw-r--r-- 1 alice alice 40 Nov  2 12:30 util.c
$ ls -v sorted
b.sh
f1.c
f2.txt
f10.txt
$ ls -m proj
Makefile, README.md, docs, src
$ ls --color=always -F proj | cat -v
Makefile
README.md
^[[0m^[[01;34mdocs^[[0m/
^[[01;34msrc^[[0m/
$ TERM=xterm ls --color=always -F proj | cat -v
Makefile
README.md
^[[0m^[[01;34mdocs^[[0m/
^[[01;34msrc^[[0m/
```
