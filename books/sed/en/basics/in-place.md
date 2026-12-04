# `-i`: edit files in place

You want to rewrite a configuration file with a single command. With the `-i` option, sed writes the result back to the input file instead of to standard output.

```console
$ cp server.conf work.conf
$ sed -i 's/8080/9090/' work.conf
$ cat work.conf
# server settings
port=9090
host=localhost
debug=false
log_level=info
```

`-i` prints nothing after the rewrite. You cannot undo the change, so you should keep a backup or check the result first.

## Keep a backup

If you write a suffix right after `-i`, the original file is saved with that suffix added.

```console
$ cp server.conf work.conf
$ sed -i.bak 's/8080/9090/' work.conf
$ ls work.conf*
work.conf  work.conf.bak
$ diff work.conf.bak work.conf
2c2
< port=8080
---
> port=9090
```

If the suffix contains an asterisk `*`, the `*` is replaced by the original file name. With `-i'bak_*'`, the backup is `bak_work.conf`. You can also put backups in a different directory (create the directory beforehand).

```console
$ mkdir backup
$ sed -i'backup/*' 's/9090/7070/' work.conf
$ ls backup
work.conf
```

## Do not write other options right after `-i`

Every character that follows `-i` directly becomes the suffix. For that reason, if you put another short option right after `-i`, you get an unintended backup.

```console
$ cp server.conf work2.conf
$ sed -iE 's/8080/9090/' work2.conf
$ ls work2.conf*
work2.conf  work2.confE
```

`-iE` is read not as `-E -i` but as `-i` with the suffix `E`, and a backup named `work2.confE` was created. To use it together with `-E`, write `-Ei`.

**If you use `-n` and `-i` together, the file ends up empty.** Because `-n` turns off autoprint, nothing is left to write back unless you write `p`.

```console
$ cp fruits.txt f.txt
$ sed -ni 's/apple/X/' f.txt
$ wc -c f.txt
0 f.txt
```

To keep the substituted lines, either write `p` or do not use `-n`.

## Rewrite several files at once

If you list several file names, each file is processed separately. `-i` also turns on `-s` (treat files as separate) automatically.

```console
$ cp hello.txt h1.txt
$ cp hello.txt h2.txt
$ sed -i 's/hello/Hi/' h1.txt h2.txt
$ cat h1.txt h2.txt
Hi world
Hi sed
goodbye world
Hi world
Hi sed
goodbye world
```

## Symbolic links break

`-i` writes to a temporary file and then renames it. If the input is a symbolic link, the link is replaced by a regular file.

```console
$ ln -s hello.txt link.txt
$ sed -i 's/hello/HELLO/' link.txt
$ ls -l link.txt | cut -c1-10
-rw-rw-r--
$ head -1 hello.txt
hello world
```

`link.txt` became a regular file (the listing starts with `-`), and the link target `hello.txt` did not change. To rewrite the file the link points to, add `--follow-symlinks`.

```console
$ rm link.txt
$ ln -s hello.txt link.txt
$ sed -i --follow-symlinks 's/hello/HELLO/' link.txt
$ ls -l link.txt | cut -c1-10
lrwxrwxrwx
$ head -1 hello.txt
HELLO world
```
