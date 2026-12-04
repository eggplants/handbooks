# `chmod` / `chown` / `chgrp`: 権限と所有者を変える

```console
$ ls -l run.sh | cut -d' ' -f1
-rw-r--r--
$ chmod u+x run.sh; ls -l run.sh | cut -d' ' -f1
-rwxr--r--
$ chmod 755 run.sh; ls -l run.sh | cut -d' ' -f1
-rwxr-xr-x
$ chmod go-rwx run.sh; ls -l run.sh | cut -d' ' -f1
-rwx------
$ chmod -R a+rX pub; stat -c '%A %n' pub pub/a
drwxr-xr-x pub
-rw-r--r-- pub/a
$ chmod --reference=run.sh pub/a; stat -c '%a' pub/a
700
$ chmod -v 600 run.sh
mode of 'run.sh' changed from 0700 (rwx------) to 0600 (rw-------)
```

権限は所有者（`u`）、グループ（`g`）、その他（`o`）のそれぞれに、読む（`r`）、書く（`w`）、実行する（`x`）の三つを与える。`chmod` は`u+x`（追加）、`go-rwx`（削除）、`a=rw`（指定）のような記号と、`755` のような 8 進の数の両方で書ける。`r` は 4、`w` は 2、`x` は 1 で、足して 1 桁にする。

![権限の 9 ビットと 8 進数の対応](../images/mode-bits.svg)

`-R` はディレクトリを再帰して適用する。**`X`（大文字）はディレクトリと、すでに実行権のあるファイルだけに実行権を付ける。** `chmod -R a+rX` がファイルを不用意に実行可能にせず、ディレクトリをたどれるようにするので、よく使われる。

## 実行できない理由を見分ける

```console
$ chmod 644 run.sh; ./run.sh; echo $?
bash: ./run.sh: Permission denied
126
$ chmod 000 run.sh; cat run.sh; echo $?
cat: run.sh: Permission denied
1
$ chmod 755 run.sh; ./run.sh
hi
```

実行権がないと `Permission denied`（126）になる。読む権限がないと、`cat` も失敗する。ディレクトリの `x` は中に入る、中のファイルをたどる権限である。

## `chown` / `chgrp`: 所有者とグループ

所有者を変えるには、通常 `root` の権限が要る。一般のユーザーが `chown` できるのは、自分のファイルのグループを、自分が属するグループに変える場合だけである。

```console
$ id -un; id -gn
alice
alice
$ chown alice run.sh; echo $?
0
$ chown alice:alice run.sh; echo $?
0
$ chgrp alice run.sh; echo $?
0
$ chown root run.sh; echo $?
chown: changing ownership of 'run.sh': Operation not permitted
1
```

`chown USER:GROUP` で所有者とグループを同時に、`chgrp` でグループだけを変える。`-R` と `-h`、`-H`、`-L` の組み合わせは[「`-H` / `-L` / `-P`: シンボリックリンクの扱い」](../common/symlinks.md)で見た。

**一般のユーザーは、自分のファイルでも、所有者を別のユーザーに変えられない。** 上の最後の例（`chown root`）は、自分のファイルを `root` に渡そうとして、権限がなくて失敗する。

## uutils では

`chmod` と `chown` は同じ出力になる。違うのは、存在しないグループを指定したときのエラーメッセージで、引用符が GNU は ‘…’、uutils は '…' になる。

```console
$ chmod 750 run.sh; stat -c '%a' run.sh
750
$ chmod -v 600 run.sh
mode of 'run.sh' changed from 0750 (rwxr-x---) to 0600 (rw-------)
$ chown root run.sh; echo $?
chown: changing ownership of 'run.sh': Operation not permitted
1
$ chgrp nosuchgroup run.sh; echo $?
chgrp: invalid group: 'nosuchgroup'
1
```
