# `mkdir` / `mktemp` / `install` / `truncate` / `shred`: 作る、一時的に作る、切り詰める、消去する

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

`mkdir -p` は途中のディレクトリをまとめて作り、すでにあってもエラーにしない。`-m` は権限を指定して作る。`rmdir -p` は空になった親もたどって消す。上の例では、`out` に `2026` が残っているので、`out` は消せずに止まる。

## `mktemp`: 一時ファイルとディレクトリ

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

`mktemp` は推測できない名前のファイルを `/tmp` に作り、その名前を出す。`-d` でディレクトリ、`-p DIR` で置く場所、`--suffix` で末尾を指定する。テンプレート（`X` の連続）を渡すと、それが実際の文字に置き換わる。権限は、ファイルが 600、ディレクトリが 700 になる。`-u` は名前だけを出して、作らない。安全のためには使わない。

**`/tmp/myscript.$$` のような名前を使うのは安全ではない。** 他のユーザーが同じ名前のシンボリックリンクを先に作って、書き込み先を奪える。`mktemp` は存在しない名前でファイルを作り（排他的に作成）、この競合を防ぐ。

一時ファイルを確実に片付けるには、シェルの `trap` と組み合わせる。

```sh
# スクリプトの先頭に書く
tmp=$(mktemp -d) || exit 1
trap 'rm -rf "$tmp"' EXIT
```

## `install`: コピーしながら権限を設定する

```console
$ install -m 755 tool.sh bin-tool; ls -l bin-tool | cut -d' ' -f1
-rwxr-xr-x
$ install -d -m 750 inst/app; ls -ld inst/app | cut -d' ' -f1
drwxr-x---
$ install -D -m 644 tool.sh deep/path/tool.sh; ls deep/path
tool.sh
```

`install` は`cp` と `chmod` と `mkdir` をまとめたコマンドで、ビルド成果物を所定の場所に置くときに使う。`-d` はディレクトリを作る、`-D` は宛先の途中のディレクトリも作る。

## `truncate` / `shred`: 大きさを変える、上書きして消す

```console
$ truncate -s 1M sparse.bin; ls -l sparse.bin | cut -d' ' -f5; du -k sparse.bin
1048576
0	sparse.bin
$ printf 'abcdef' > t.txt; truncate -s 3 t.txt; cat t.txt; echo
abc
$ truncate -s +2 t.txt; od -c t.txt | head -n 1
0000000   a   b   c  \0  \0
```

`truncate -s SIZE` はファイルを指定の大きさにする。大きくするときは、0 のバイトで埋める。この例の `sparse.bin` は1 MiB の見かけだが、ディスクはほとんど使わない（`du` が 0）。

`shred` はファイルの中身を乱数で上書きしてから消す。

```console
$ printf 'secret\n' > s.txt; shred -u -v -n 1 s.txt 2>&1 | head -n 3; ls s.txt
shred: s.txt: pass 1/1 (random)...
shred: s.txt: removing
shred: s.txt: renamed to 00000
ls: cannot access 's.txt': No such file or directory
```

**`shred` はジャーナリングや CoW のファイルシステム、SSD では、中身が確実に消えることを保証しない。** 上書きしたつもりのデータが別の場所に残りうるからである。

## uutils では

ここに挙げた例は uutils でも GNU と同じ出力になる。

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
