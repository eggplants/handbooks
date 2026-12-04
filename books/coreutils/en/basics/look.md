# `ls` / `cat` / `head` / `tail`: view files

What is in the directory? What does the file say? These are the first things you want to know.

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

With no arguments, `ls` lists the contents of the current directory; with arguments, it lists the files and the contents of the directories you name. The list is in name order. Output to a terminal is arranged in several columns, and output to a pipe or `>` is printed one name per line. The examples in this book capture the output through a pipe, so they show one name per line. `-l` adds the file type and permissions, link count, owner, group, size, and modification time.

```console
$ cat proj/README.md
# proj

A small sample project.
$ cat proj/src/main.c proj/src/util.c
#include <stdio.h>
int main(void) { puts("hello"); return 0; }
int add(int a, int b) { return a + b; }
```

`cat` prints its argument files one after another. With no arguments, it reads standard input.

For long files, `head` and `tail` are the right tools.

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

`head -n 3` prints the first 3 lines, and `tail -n 2` prints the last 2 lines. `tail -n +11` prints everything from line 11 onward.

```console
$ wc -l access.log
12 access.log
```

Count lines with `wc -l`.

## In uutils

The commands so far produce the same output.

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
