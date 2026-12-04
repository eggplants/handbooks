# `cp` / `mv` / `rm` / `mkdir`: manage files

```console
$ mkdir backup
$ cp access.log backup/
$ ls backup
access.log
$ cp access.log backup/access.log.1
$ mv backup/access.log.1 backup/old.log
$ ls backup
access.log
old.log
```

`mkdir` creates a directory. `cp` duplicates a file; if the destination is a directory, it places the copy inside under the same name. `mv` renames a file or moves it to another directory.

To handle a whole directory, use `cp -r` and `rm -r`.

```console
$ cp -r proj proj.bak
$ ls proj.bak
Makefile
README.md
docs
src
$ rm -r proj.bak
$ ls
access.log
backup
proj
```

`rm` deletes files without going through a trash can, and there is no way to undo it. To confirm each deletion, add `-i`; to see what was removed, add `-v`.

```console
$ rm -v backup/old.log backup/access.log
removed 'backup/old.log'
removed 'backup/access.log'
$ rmdir backup
$ rmdir backup
rmdir: failed to remove 'backup': No such file or directory
```

`rmdir` removes only empty directories. The first call succeeds because the directory was emptied by the removals above; the second fails with an error because the directory no longer exists.

## Behavior to watch for

**`mv` and `cp` overwrite an existing file of the same name at the destination without asking.** To avoid overwriting, add `-n` (keep the existing file) or `-i` (ask first).

```console
$ cp -n b.txt a.txt; cat a.txt
old
$ cp b.txt a.txt; cat a.txt
new
```

## In uutils

The examples listed here produce the same output in uutils as in GNU.

```console
$ mkdir backup
$ cp access.log backup/
$ mv backup/access.log backup/old.log
$ rm -v backup/old.log
removed 'backup/old.log'
```
