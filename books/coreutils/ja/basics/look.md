# `ls` / `cat` / `head` / `tail`: ファイルを見る

ディレクトリに何があるのか、ファイルに何が書いてあるのか。まず知りたいのは、これである。

```console
$ ls
access.log
proj
$ ls -l
total 4
-rw-r--r-- 1 alice alice 957 Nov  3 09:26 access.log
drwxr-xr-x 4 alice alice 120 Nov  1 09:00 proj
$ ls proj
Makefile
README.md
docs
src
```

`ls` は引数がなければカレントディレクトリの、あればその名前のファイルやディレクトリの中身を、名前順に並べる。端末に出すときは複数の列に並べ、パイプや `>` でつなぐと 1 行に 1 つずつ出す。本書の例は出力をパイプで受け取って載せているので、1 行に 1 つずつ並ぶ。`-l` を付けると、種類と権限、リンク数、所有者、グループ、サイズ、更新時刻が加わる。

```console
$ cat proj/README.md
# proj

A small sample project.
$ cat proj/src/main.c proj/src/util.c
#include <stdio.h>
int main(void) { puts("hello"); return 0; }
int add(int a, int b) { return a + b; }
```

`cat` は引数のファイルを順につなげて出力する。引数がなければ、標準入力を読む。

長いファイルには、`head` と `tail` が向いている。

```console
$ head -n 3 access.log
192.0.2.10 - - [03/Nov/2026:09:15:01 +0000] "GET /index.html HTTP/1.1" 200 5120
192.0.2.11 - - [03/Nov/2026:09:15:07 +0000] "GET /about.html HTTP/1.1" 200 2048
192.0.2.10 - - [03/Nov/2026:09:16:42 +0000] "GET /css/site.css HTTP/1.1" 200 812
$ tail -n 2 access.log
192.0.2.10 - - [03/Nov/2026:09:24:50 +0000] "GET /css/site.css HTTP/1.1" 304 0
192.0.2.11 - - [03/Nov/2026:09:25:27 +0000] "GET /missing.html HTTP/1.1" 404 196
$ tail -n +11 access.log
192.0.2.10 - - [03/Nov/2026:09:24:50 +0000] "GET /css/site.css HTTP/1.1" 304 0
192.0.2.11 - - [03/Nov/2026:09:25:27 +0000] "GET /missing.html HTTP/1.1" 404 196
```

`head -n 3` は先頭の 3 行、`tail -n 2` は末尾の 2 行を出す。`tail -n +11` は11 行目以降のすべてを出す。

```console
$ wc -l access.log
12 access.log
```

行数は `wc -l` で数える。

## uutils では

ここまでのコマンドは同じ出力になる。

```console
$ ls proj
Makefile
README.md
docs
src
$ head -n 3 access.log
192.0.2.10 - - [03/Nov/2026:09:15:01 +0000] "GET /index.html HTTP/1.1" 200 5120
192.0.2.11 - - [03/Nov/2026:09:15:07 +0000] "GET /about.html HTTP/1.1" 200 2048
192.0.2.10 - - [03/Nov/2026:09:16:42 +0000] "GET /css/site.css HTTP/1.1" 200 812
$ wc -l access.log
12 access.log
```
