# ディレクトリの内容を記録して、あとで比べる

バックアップを別の場所に写した。写し終えたあと、内容が同じか確かめたい。

```console
$ (cd proj && find . -type f -print0 | sort -z | xargs -0 sha256sum > ../manifest.txt)
$ cat manifest.txt
03c315fce6f1d039d222416a7396a8c83ca419c79712e7bc8b9755ae8d3307f0  ./Makefile
68c3422e3d71c76e7c6cd1b905c36d9a0a389eb3fcabcc0a1162a57959a6c0e2  ./README.md
a7f309f5ade82d9310d8ce94e5ae4d1e09242986d822628e0b56169ca1721fcb  ./docs/usage.txt
ae83976b2b23d8034f4a4bff5713ad798322132e952dbcc9e943534ac39805ed  ./src/main.c
23cf718c49184de97b2e966b9426178d82ba04d4f3b591c7ed5fcb6b623f7afb  ./src/util.c
$ (cd proj.copy && sha256sum -c ../manifest.txt)
./Makefile: OK
./README.md: OK
./docs/usage.txt: OK
./src/main.c: OK
./src/util.c: OK
$ echo 'x' >> proj.copy/README.md; rm proj.copy/Makefile
$ (cd proj.copy && sha256sum -c ../manifest.txt 2>&1); echo $?
sha256sum: ./Makefile: No such file or directory
./Makefile: FAILED open or read
./README.md: FAILED
./docs/usage.txt: OK
./src/main.c: OK
./src/util.c: OK
sha256sum: WARNING: 1 listed file could not be read
sha256sum: WARNING: 1 computed checksum did NOT match
1
```

1 つ目は元のディレクトリのすべてのファイルのハッシュを、`manifest.txt` に記録する。`-print0` と `xargs -0` は名前に空白があっても壊れないように、NUL で区切る。`sort -z` で、順序を固定する。`sha256sum -c` で、コピー先を検証する。変更や欠落を見つけると、終了ステータスが 1 になる。

## 二つのディレクトリのファイル名の差を取る

```console
$ (cd proj && find . -type f | sort) > a.list
$ (cd proj.copy && find . -type f | sort) > b.list
$ comm -3 a.list b.list
./Makefile
```

`comm -3` は片方にしかない名前を出す。ここでは、欠落した `Makefile` が出る。

## 時刻と権限まで比べる

内容のハッシュは時刻と権限を見ない。それらも比べるなら、`stat` の出力を記録する。

```console
$ (cd proj && find . -type f | sort | xargs stat -c '%a %Y %n') > meta.a
$ cat meta.a
644 1793622600 ./Makefile
644 1793527200 ./README.md
644 1793692800 ./docs/usage.txt
644 1793527200 ./src/main.c
644 1793622600 ./src/util.c
```

## uutils では

ここで使ったコマンドは、uutils でも GNU と同じ出力になる。

```console
$ (cd proj && sha256sum -c ../manifest.txt); echo $?
./Makefile: OK
./README.md: OK
./docs/usage.txt: OK
./src/main.c: OK
./src/util.c: OK
0
$ (cd proj && find . -type f | sort | xargs stat -c '%a %Y %n') | head -n 2
644 1793622600 ./Makefile
644 1793527200 ./README.md
```
