# `cp` / `mv` / `rm`: copy, move, remove

```console
$ cp access.log copy.log
$ cp -r proj proj2
$ cp -a proj proj3
$ find proj proj2 proj3 -name main.c -newer proj/Makefile
proj2/src/main.c
```

`cp -r` copies a directory recursively. The modification time of a copied file is the time of the copy. The `find` above looks for a `main.c` that is newer than `proj/Makefile`. Only `proj2`, copied with `-r`, is found; `proj3`, copied with `-a`, keeps the original times and so is not found. `cp -a` (`--archive`) carries over permissions, owner, timestamps, and links as faithfully as it can. It is the standard choice for backups. To carry over attributes individually, use `-p` (`--preserve=mode,ownership,timestamps`).

## Overwriting and confirmation

```console
$ cp -n src.txt dst.txt; echo $?; cat dst.txt
0
old
$ echo n | cp -i src.txt dst.txt; echo; cat dst.txt
cp: overwrite 'dst.txt'? 
old
$ cp -b src.txt dst.txt; ls dst.txt*; cat dst.txt~
dst.txt
dst.txt~
old
$ cp -u src.txt dst.txt; echo $?
0
$ cp -v src.txt dst2.txt
'src.txt' -> 'dst2.txt'
$ cp --update=none src.txt dst.txt
```

`-n` does not overwrite, `-i` asks for confirmation, `-b` keeps the original file under a name with `~` appended, and `-u` overwrites only when the source is newer. `-v` shows what is being done. `--update=none` silently skips existing files. `--update=none-fail` skips them and also reports a failure.

## `-t` / `-T`: decide how the destination is read

```console
$ mkdir dest; cp -t dest src.txt dst.txt; ls dest
dst.txt
src.txt
$ cp src.txt dest/new.txt; ls dest
dst.txt
new.txt
src.txt
$ printf 'a.c\nb.c\n' | xargs cp -t dest
```

`cp -t DIR FILE...` puts the destination first. It is useful with `xargs`, which appends the names it receives. `-T` always treats the destination as a file.

## `--reflink`: copy by sharing contents

On a file system that supports CoW (copy-on-write), such as Btrfs or XFS, `--reflink=auto` creates a copy that shares its contents. No data is duplicated, so even a huge file finishes at once.

## `mv`: move and rename

```console
$ mv src.txt moved.txt
$ mv -v dst.txt dest/
renamed 'dst.txt' -> 'dest/dst.txt'
$ mv -n moved.txt dest/dst.txt; ls . dest
.:
a.c
access.log
b.c
copy.log
dest
dst.txt~
dst2.txt
moved.txt
proj
proj2
proj3

dest:
a.c
b.c
dst.txt
new.txt
src.txt
$ mv dest dest2
```

The main options of `mv` are the same as those of `cp`: `-i`, `-n`, `-b`, `-u`, `-t`, `-T`, and `-v`. Within the same file system it only changes a name, so it is fast. To another file system, it copies and then deletes the original.

## `rm`: delete

```console
$ rm d/a
$ rm d; echo $?
rm: cannot remove 'd': Is a directory
1
$ rm -r d; ls
a.c
access.log
b.c
copy.log
dest2
dst.txt~
dst2.txt
moved.txt
proj
proj2
proj3
$ rm -f nosuch; echo $?
0
$ rm nosuch; echo $?
rm: cannot remove 'nosuch': No such file or directory
1
```

By default, `rm` does not delete directories. `-r` deletes a directory with its contents, and `-f` suppresses confirmation and "does not exist" errors. Nothing goes through a trash can, and there is no standard way to get files back. `-I` asks for confirmation once, before deleting three or more files or deleting recursively.

**By default, you cannot delete `/` with `rm -rf` by accident.** `--preserve-root` is enabled by default, and a request that targets `/` is refused. `--no-preserve-root` turns it off, but you should not use it.

```console
$ rm -rf / 2>&1 | head -n 3
rm: it is dangerous to operate recursively on '/'
rm: use --no-preserve-root to override this failsafe
```

## In uutils

The examples listed here produce the same output in uutils as in GNU.

```console
$ cp -a proj proj4
$ cp -u src.txt dst.txt; echo $?
0
$ rm -rf / 2>&1 | head -n 3
rm: it is dangerous to operate recursively on '/'
rm: use --no-preserve-root to override this failsafe
$ mv -v dst.txt dest/
renamed 'dst.txt' -> 'dest/dst.txt'
```
