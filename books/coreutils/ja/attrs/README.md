# 一覧と属性

`ls -l` の 1 行には、ファイルの種類、権限、リンク数、所有者、グループ、サイズ、更新時刻、名前が詰まっている。これらはファイルの中身ではなく、ファイルに付いた情報（メタデータ）で、`ls` が見せ、`stat` が詳しく見せ、`touch`、`chmod`、`chown`、`chgrp` が書き換える。

![ls -l の 1 行が示す情報](../images/ls-anatomy.svg)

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
