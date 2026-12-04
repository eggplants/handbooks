# Listings and attributes

One line of `ls -l` packs in the file type, permissions, link count, owner, group, size, modification time, and name. These are not the contents of the file but information attached to it (metadata). `ls` shows it, `stat` shows it in more detail, and `touch`, `chmod`, `chown`, and `chgrp` rewrite it.

![What one line of ls -l shows](../images/ls-anatomy.svg)

```console
$ ls -l access.log proj
-rw-r--r-- 1 alice alice 957 Nov  3 09:26 access.log

proj:
total 8
-rw-r--r-- 1 alice alice 38 Nov  2 12:30 Makefile
-rw-r--r-- 1 alice alice 32 Nov  1 10:00 README.md
drwxr-xr-x 2 alice alice 60 Nov  1 09:00 docs
drwxr-xr-x 2 alice alice 80 Nov  1 09:00 src
```
