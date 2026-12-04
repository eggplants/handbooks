# `ls`: list directory contents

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

`-a` prints names that start with `.` (hidden files), including `.` and `..`; `-A` prints them without `.` and `..`. `-F` appends a symbol for the file type after each name (`/` for a directory, `*` for an executable, `@` for a link). `-d` prints a directory's own name instead of its contents. `-R` recurses.

## `-l`: print details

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

`-l` prints the file type and permissions, link count, owner, group, size, modification time, and name. `-h` writes sizes with `K` and `M`. `-n` prints owners as numbers instead of names. For ordering, `-S` sorts by size, `-t` by modification time with the newest first, and `-r` reverses the order. `--time-style` sets the format of the time.

## `--sort` / `-X` / `-v`: change the sort order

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

`-v` reads digits as numbers when sorting (`f2` comes before `f10`). `-X` sorts by extension. `--group-directories-first` puts directories at the top.

## Columns on a terminal, one per line in a pipe

When writing to a terminal, `ls` arranges names in several columns. When piped, it prints one name per line. `-1` forces one per line even on a terminal, and `-C` forces columns even in a pipe.

```console
$ ls -C proj
Makefile  README.md  docs  src
$ ls -x proj
Makefile  README.md  docs  src
$ ls -m proj
Makefile, README.md, docs, src
```

## `--color` / `dircolors`: add colors

Adding `--color=auto` colors names by file type, but only on a terminal. The colors are determined by the environment variable `LS_COLORS`, and `dircolors` generates its default value.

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

Colors are specified with escape sequences such as `^[[01;34m`, which `cat -v` makes visible. **GNU `ls` does not add colors, even with `--color=always`, when the environment variable `TERM` names a terminal it does not know (such as `dumb` in this container) and `COLORTERM` is empty.** The first example, with `TERM=xterm`, prints the directories in blue.

## In uutils

Apart from colors, the output is the same. As for colors, uutils follows `--color=always` and adds them even when `TERM=dumb`.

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
