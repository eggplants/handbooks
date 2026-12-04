# `stat` / `touch`: 詳しく調べる、時刻を変える

```console
$ stat -c 'Access: %x' proj/Makefile
Access: 2026-11-02 12:30:00.000000000 +0000
$ stat -c 'Modify: %y' proj/Makefile
Modify: 2026-11-02 12:30:00.000000000 +0000
$ stat -c '%n %s %a %U' proj/Makefile
proj/Makefile 38 644 alice
$ stat -c '%A %h %y' proj/Makefile
-rw-r--r-- 1 2026-11-02 12:30:00.000000000 +0000
$ stat -f -c '%T' .
tmpfs
$ stat --printf='%n: %F\n' proj proj/Makefile
proj: directory
proj/Makefile: regular file
```

`stat` は引数なしではファイルの属性をすべて（サイズ、i ノード、権限、所有者、四つの時刻）出す。四つの時刻のうち、`Access` は最後に読んだ時刻、`Modify` は中身が最後に変わった時刻（`ls -l` が出す）、`Change` は属性（権限や所有者）も含めて最後に変わった時刻、`Birth` は作られた時刻である。上の例は `Access` と `Modify` だけを取り出している。`-c` で書式を指定し、`%s`（サイズ）、`%a`（8 進の権限）、`%U`（所有者）、`%y`（更新時刻）などを並べる。`-f` はファイルシステムを調べる。

## `touch`: 時刻を変える、空のファイルを作る

```console
$ touch new.txt; stat -c '%s' new.txt
0
$ touch -d '2026-11-03 09:00:00' new.txt; stat -c '%y' new.txt
2026-11-03 09:00:00.000000000 +0000
$ touch -r proj/Makefile new.txt; stat -c '%y' new.txt
2026-11-02 12:30:00.000000000 +0000
$ touch -d '2 days ago' -r proj/Makefile new.txt; stat -c '%y' new.txt
2026-10-31 12:30:00.000000000 +0000
$ touch -t 202611030900 -r proj/Makefile new.txt
touch: cannot specify times from more than one source
Try 'touch --help' for more information.
$ touch -d '2 days ago' new.txt; test new.txt -nt proj/Makefile && echo newer || echo older
newer
$ touch -c nosuch; ls nosuch
ls: cannot access 'nosuch': No such file or directory
$ touch -a -d '2026-11-03 09:00:00' new.txt; stat -c '%x' new.txt
2026-11-03 09:00:00.000000000 +0000
```

`touch FILE` はファイルがなければ空で作り、あれば更新時刻を今にする。`-d` は`2 days ago` のような自然な書き方も受け付ける。`-t` は `[[CC]YY]MMDDhhmm[.ss]`、`-r FILE` は他のファイルの時刻に合わせる。`-t` は `-d` や `-r` と同時には指定できず、上の例のように失敗する。`-d` と `-r` は同時に指定できて、`-d` の `2 days ago` のような相対的な指定は、今ではなく `-r` のファイルの時刻から数える。`-c` はファイルを作らない。`-a` はアクセス時刻だけ、`-m` は更新時刻だけを変える。

## ファイルの新しさを比べる

`make` のように、新しさで処理を決めるときは、`test` の `-nt` と `-ot`、または `find -newer` を使う。

```console
$ test proj/src/util.c -nt proj/src/main.c && echo "util.c is newer"
util.c is newer
```

## uutils では

`-t` を `-d` や `-r` と同時に指定したときのエラーの出し方が違う。GNU は、上の例のとおり、`cannot specify times from more than one source` の 1 行に `Try 'touch --help' for more information.` を添えて出す。uutils は引数の組み合わせを説明する複数行のメッセージを出す。`-d` と `-r` の組み合わせや `stat` は、GNU と同じ出力になる。

```console
$ touch -t 202611030900 -r proj/Makefile new.txt
error: the argument '-t <STAMP>' cannot be used with '--reference <FILE>'

For more information, try '--help'.
$ touch -d '2 days ago' -r proj/Makefile new.txt; stat -c '%y' new.txt
2026-10-31 12:30:00.000000000 +0000
$ stat -c '%n %s %a %U' proj/Makefile
proj/Makefile 38 644 alice
$ stat -f -c '%T' .
tmpfs
```
