# `cp` / `mv` / `rm`: コピーする、移す、消す

```console
$ cp access.log copy.log
$ cp -r proj proj2
$ cp -a proj proj3
$ find proj proj2 proj3 -name main.c -newer proj/Makefile
proj2/src/main.c
```

`cp -r` はディレクトリを再帰的にコピーする。コピーしたファイルの更新時刻は、コピーした時点の値になる。上の `find` は`proj/Makefile` より新しい `main.c` を探している。`-r` でコピーした `proj2` だけが見つかり、`-a` でコピーした `proj3` は元の時刻を保つので見つからない。`cp -a`（`--archive`）は、権限、所有者、タイムスタンプ、リンクを、できるだけそのまま引き継ぐ。バックアップ用途の標準である。個別に引き継ぐには `-p`（`--preserve=mode,ownership,timestamps`）を使う。

## 上書きと確認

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

`-n` は上書きしない、`-i` は確認する、`-b` は元のファイルを `~` を付けた名前で残す、`-u` は新しいときだけ上書きする。`-v` は処理を表示する。`--update=none` は既存のファイルを黙って飛ばす。`--update=none-fail` は飛ばしたうえで失敗として報告する。

## `-t` / `-T`: 宛先の読み方を決める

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

`cp -t DIR FILE...` は宛先を先に書く。`xargs` で、渡された名前をつなぐときに使える。`-T` は宛先を必ずファイルとして扱う。

## `--reflink`: 中身を共有してコピーする

CoW 対応のファイルシステム（Btrfs や XFS）では、`--reflink=auto` で、中身を共有するコピーを作る。データの複製が起こらないので、巨大なファイルでもすぐに終わる。

## `mv`: 移す、名前を変える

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

`mv` の主なオプションは `cp` と同じ `-i`、`-n`、`-b`、`-u`、`-t`、`-T`、`-v` である。同じファイルシステム内では名前の付け替えだけなので、速い。別のファイルシステムへはコピーして元を消す。

## `rm`: 消す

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

`rm` は既定ではディレクトリを消さない。`-r` でディレクトリごと、`-f` で確認と「存在しない」エラーを抑える。ごみ箱は通らず、取り戻す標準の手段はない。`-I` は3 つ以上のファイルや再帰的な削除の前に 1 回だけ確認する。

**`rm -rf` で `/` を消す事故は、既定で防がれる。** `--preserve-root` が既定で有効で、`/` を対象にすると拒否される。`--no-preserve-root` で解除されるが、使うべきではない。

```console
$ rm -rf / 2>&1 | head -n 3
rm: it is dangerous to operate recursively on '/'
rm: use --no-preserve-root to override this failsafe
```

## uutils では

ここに挙げた例は uutils でも GNU と同じ出力になる。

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
