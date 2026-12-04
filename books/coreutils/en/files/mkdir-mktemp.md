# `mkdir` / `mktemp` / `install` / `truncate` / `shred`: create, create temporary files, truncate, erase

```console
$ mkdir -p out/2026/11
$ mkdir -m 700 secret
$ ls -ld secret | cut -d' ' -f1
drwx------
$ mkdir out; echo $?
mkdir: cannot create directory ‘out’: File exists
1
$ mkdir -pv out/a/b
mkdir: created directory 'out/a'
mkdir: created directory 'out/a/b'
$ rmdir -p out/a/b; ls out
rmdir: failed to remove directory 'out': Directory not empty
2026
```

`mkdir -p` creates all the intermediate directories at once and does not treat an existing directory as an error. `-m` sets the permissions at creation. `rmdir -p` also removes parent directories that have become empty. In the example above, `out` still contains `2026`, so `out` cannot be removed and the command stops.

## `mktemp`: temporary files and directories

```console
$ f=$(mktemp); echo "$f" | sed 's/[A-Za-z0-9]\{10\}$/XXXXXXXXXX/'; ls -l "$f" | cut -d' ' -f1
/tmp/tmp.XXXXXXXXXX
-rw-------
$ d=$(mktemp -d); test -d "$d" && echo dir; ls -ld "$d" | cut -d' ' -f1
dir
drwx------
$ mktemp ./work.XXXXXX | sed 's/[A-Za-z0-9]\{6\}$/XXXXXX/'
./work.XXXXXX
$ mktemp --suffix=.log ./job.XXXX | sed 's/[A-Za-z0-9]\{4\}\.log$/XXXX.log/'
./job.XXXX.log
$ mktemp -u | sed 's#/tmp/tmp\..*#/tmp/tmp.XXXXXXXXXX#'
/tmp/tmp.XXXXXXXXXX
```

`mktemp` creates a file with an unguessable name in `/tmp` and prints that name. `-d` creates a directory instead, `-p DIR` sets where to put it, and `--suffix` sets the ending. If you pass a template (a run of `X`), it is replaced with actual characters. The permissions are 600 for a file and 700 for a directory. `-u` prints only a name and does not create anything; do not use it where safety matters.

**Using a name such as `/tmp/myscript.$$` is not safe.** Another user can create a symbolic link with the same name first and take over where you write. `mktemp` creates the file under a name that does not yet exist (exclusive creation), which prevents this race.

To make sure temporary files are cleaned up, combine it with the shell's `trap`.

```sh
# Put this at the top of the script
tmp=$(mktemp -d) || exit 1
trap 'rm -rf "$tmp"' EXIT
```

## `install`: copy and set permissions at the same time

```console
$ install -m 755 tool.sh bin-tool; ls -l bin-tool | cut -d' ' -f1
-rwxr-xr-x
$ install -d -m 750 inst/app; ls -ld inst/app | cut -d' ' -f1
drwxr-x---
$ install -D -m 644 tool.sh deep/path/tool.sh; ls deep/path
tool.sh
```

`install` combines `cp`, `chmod`, and `mkdir` in one command, and is used to put build artifacts in their designated places. `-d` creates directories, and `-D` also creates the intermediate directories of the destination.

## `truncate` / `shred`: change the size, overwrite and delete

```console
$ truncate -s 1M sparse.bin; ls -l sparse.bin | cut -d' ' -f5; du -k sparse.bin
1048576
0	sparse.bin
$ printf 'abcdef' > t.txt; truncate -s 3 t.txt; cat t.txt; echo
abc
$ truncate -s +2 t.txt; od -c t.txt | head -n 1
0000000   a   b   c  \0  \0
```

`truncate -s SIZE` sets a file to the given size. When it makes the file larger, it fills the new part with zero bytes. `sparse.bin` in this example looks like 1 MiB, but it uses almost no disk space (`du` shows 0).

`shred` overwrites the contents of a file with random data and then deletes it.

```console
$ printf 'secret\n' > s.txt; shred -u -v -n 1 s.txt 2>&1 | head -n 3; ls s.txt
shred: s.txt: pass 1/1 (random)...
shred: s.txt: removing
shred: s.txt: renamed to 00000
ls: cannot access 's.txt': No such file or directory
```

**On journaling or CoW file systems and on SSDs, `shred` does not guarantee that the contents are really erased.** Data you thought you overwrote can remain somewhere else.

## In uutils

The examples listed here produce the same output in uutils as in GNU.

```console
$ mkdir -pv out2/a/b
mkdir: created directory 'out2'
mkdir: created directory 'out2/a'
mkdir: created directory 'out2/a/b'
$ mktemp --suffix=.log ./job.XXXX | sed 's/[A-Za-z0-9]\{4\}\.log$/XXXX.log/'
./job.XXXX.log
$ install -D -m 644 tool.sh deep2/path/tool.sh; ls deep2/path
tool.sh
$ truncate -s 3 t.txt; cat t.txt; echo
abc
```
