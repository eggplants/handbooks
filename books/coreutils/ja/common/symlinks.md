# `-H` / `-L` / `-P`: シンボリックリンクの扱い

シンボリックリンクは別のファイルやディレクトリの名前を指す小さなファイルである。ディレクトリを再帰的にたどるコマンドは、リンクに出会ったとき、リンクそのものを扱うのか、指す先を扱うのかを決めなければならない。

```console
$ ls -l
total 0
lrwxrwxrwx 1 alice alice  4 Nov  3 09:00 link -> real
drwxr-xr-x 3 alice alice 60 Nov  3 09:00 real
$ ls link
sub
$ ls -l link
lrwxrwxrwx 1 alice alice 4 Nov  3 09:00 link -> real
$ ls -l link/
total 0
drwxr-xr-x 2 alice alice 60 Nov  3 09:00 sub
```

`ls link` は`link` が指すディレクトリの中身を出す。ところが `ls -l link` はリンクそのものを 1 行で出す。末尾の `/` を付けると、ディレクトリとして扱われる。

## `-H` / `-L` / `-P`: たどるリンクを選ぶ

`chmod`、`chown`、`chgrp` は`-R` と一緒に使うと、三つのオプションでたどるリンクを選べる。`cp -R`、`du`、`ls` にも同じ名前のオプションがある。複数を指定したときは、最後のものが効く。

| オプション | 動作 |
|---|---|
| `-P` | リンクをたどらない。既定である |
| `-H` | コマンドラインで直接渡されたリンクだけをたどる |
| `-L` | 出会ったリンクをすべてたどる |

![-P、-H、-L でたどるリンク](../images/symlink-options.svg)

```console
$ mkdir copy1 copy2 copy3
$ cp -RP link copy1/
$ cp -RH link copy2/
$ cp -RL link copy3/
$ stat -c '%F: %n' copy1/link copy2/link copy3/link
symbolic link: copy1/link
directory: copy2/link
directory: copy3/link
$ du -s link
0	link
$ du -sH link
4	link
$ du -sL link
4	link
```

`cp -R` は既定ではリンクそのものをコピーする。`-H` と `-L` では、リンクが指す先の中身がコピーされて、コピー先は普通のディレクトリになる。`du` も、`-P` ではリンクそのものの大きさ（0）、`-H` と `-L` では指す先の大きさを数える。

`ls` は少し違う。`-l` なしの `ls link` はコマンドラインのリンクを自動でたどる。`-l` を付けると、`-H` か `-L` を付けない限りたどらない。

```console
$ ls -lH link
total 0
drwxr-xr-x 2 alice alice 60 Nov  3 09:00 sub
$ ls -lL link
total 0
drwxr-xr-x 2 alice alice 60 Nov  3 09:00 sub
```

**`-L` を `-R` と組み合わせるのは、安全とは言えない。** ディレクトリをたどっている最中に、攻撃者が任意の場所を指すリンクを置くと、そこに対して操作が行われてしまうからである。`chown -R -L` のような使い方はドキュメントも警告している。

## リンクそのものを変える

リンクをたどる範囲を決めるのが `-H`、`-L`、`-P` である。これとは別に、リンクそのものを変えるのか、指す先を変えるのかを選ぶオプションがある（`--dereference`、`-h`）。`chmod` と `chown` は`-h` なしではリンクの指す先を変える。

```console
$ chmod 700 link; ls -ld real link
lrwxrwxrwx 1 alice alice  4 Nov  3 09:00 link -> real
drwx------ 3 alice alice 60 Nov  3 09:00 real
$ stat -c '%N %F' link
link -> real symbolic link
$ stat -L -c '%N %F' link
link directory
```

**末尾に `/` を付けたリンクを `rm` に渡すと、リンクは消えない。** ディレクトリとして扱われ、エラーになる。

```console
$ rm link/
rm: cannot remove 'link/': Is a directory
$ rm link
$ ls
copy1
copy2
copy3
real
```

## uutils では

`cp -RH` で、結果が GNU と異なる。

```console
$ mkdir copy4; ln -s real link; cp -RH link copy4/; ls -l copy4
cp: 'link' -> 'copy4/link': Is a directory
total 0
-rw------- 1 alice alice 0 Dec  4 13:35 link
```
