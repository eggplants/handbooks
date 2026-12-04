# `id` / `uname` / `nproc` / `who`: ユーザーとマシンの情報

スクリプトは「誰として動いているか」と「どのマシンで動いているか」をよく確かめる。

```console
$ whoami
alice
$ id
uid=1000(alice) gid=1000(alice) groups=1000(alice)
$ id -u
1000
$ id -un
alice
$ id -G
1000
$ id -Gn
alice
$ groups
alice
$ id root
uid=0(root) gid=0(root) groups=0(root)
$ id nosuchuser; echo $?
id: ‘nosuchuser’: no such user
1
```

`whoami` は有効なユーザー名を出す。`id` はユーザー ID、グループ ID、所属する全グループを出す。`-u` はユーザー ID、`-g` はグループ ID、`-G` は全グループの ID で、`-n` を足すと名前になる。`id -u` が 0 かどうかは `root` として動いているかを確かめる定番である。

```console
$ test "$(id -u)" -eq 0 && echo "root" || echo "not root"
not root
```

## `uname`: OS とマシン

```console
$ uname -s
Linux
$ uname -m
x86_64
$ uname -n
example
$ uname -o
GNU/Linux
```

`-s` はカーネルの名前、`-m` はハードウェアの種類（CPU のアーキテクチャ）、`-n` はホスト名、`-o` は OS 名である。`-r` はカーネルのバージョン、`-a` はすべてを出す。`hostname` や `arch` は既定のビルドでは coreutils に入らないので、`uname -n` と `uname -m` を使うと、環境による違いを避けられる。

## `nproc`: 使える CPU の数

```console
$ nproc | grep -qE '^[0-9]+$' && echo 'a number'
a number
$ OMP_NUM_THREADS=2 nproc
2
$ nproc --ignore=1 | grep -qE '^[0-9]+$' && echo 'a number'
a number
```

`nproc` は現在のプロセスが使える CPU の数を出す。`make -j$(nproc)` のように、並列度の既定に使う。環境変数 `OMP_NUM_THREADS` が設定されていると、その値を返す。`--all` は使えないものも含む全数を出す。

## `who` / `users` / `pinky`: ログイン中のユーザー

```console
$ who
$ users
$ who -q

# users=0
```

`who` はログイン中のユーザーを出す。`users` はユーザー名だけを並べ、`who -q` は人数も出す。このコンテナにはログインのセッションがないので、`who` と `users` の出力は空になる。

## uutils では

ここに挙げた例は uutils でも GNU と同じ出力になる。

```console
$ id
uid=1000(alice) gid=1000(alice) groups=1000(alice)
$ id -Gn
alice
$ uname -s
Linux
$ uname -n
example
$ who
$ logname; echo $?
root
0
$ OMP_NUM_THREADS=2 nproc
2
$ OMP_NUM_THREADS=2 nproc
2
```
