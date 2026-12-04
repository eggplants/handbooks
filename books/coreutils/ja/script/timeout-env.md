# `timeout` / `sleep` / `env` / `nice` / `nohup` / `stdbuf`: 実行を制御する

## `timeout`: 時間を制限する

```console
$ timeout 1 sleep 5; echo $?
124
$ timeout 2 sleep 0.1; echo $?
0
$ (timeout -s KILL 1 sleep 5) 2>/dev/null; echo $?
bash:    21 Killed                     ( timeout -s KILL 1 sleep 5 ) 2> /dev/null
137
$ timeout --preserve-status 1 sleep 5; echo $?
143
$ (timeout -k 1 1 sh -c 'trap "" TERM; sleep 5') 2>/dev/null; echo $?
bash:    31 Killed                     ( timeout -k 1 1 sh -c 'trap "" TERM; sleep 5' ) 2> /dev/null
137
$ timeout 1s sleep 1m; echo $?
124
```

`timeout 時間 コマンド` は指定の時間でコマンドを止める。時間には `s`、`m`、`h`、`d` を付けられる。時間切れのときの終了ステータスは 124 である。`-s` は止めるのに送るシグナル（既定は `TERM`）を、`-k` はそれでも終わらないときに `KILL` を送るまでの猶予を指定する。`--preserve-status` を付けると、124 でなく、コマンド自身（シグナルで終わったときは 128 にシグナル番号を足した値）の終了ステータスを返す。

**`timeout` は`TERM` を無視するプログラムを止められない。** その場合は `-k` を付ける。上の 5 つ目の例は `TERM` を無視する `sh` を、1 秒後に `KILL` で止めており、終了ステータスは 137（128 + 9）になる。

## `sleep`: 待つ

```console
$ sleep 0.2; echo done
done
$ sleep 1m 1s & kill $!; wait $! 2>/dev/null; echo $?
143
```

`sleep` は指定の時間待つ。`0.2` のような小数、`s`、`m`、`h`、`d` の単位が使え、複数の引数は足される。

## `env`: 環境を整えて実行する

```console
$ env FOO=bar sh -c 'echo $FOO'
bar
$ FOO=1 BAR=2 env | grep -E '^(FOO|BAR)='
BAR=2
FOO=1
$ env -i sh -c 'env | wc -l'
1
$ env -u HOME sh -c 'echo ${HOME-unset}'
unset
$ env -C / pwd
/
$ env -S 'echo a b'
a b
$ printenv HOME
/home/alice
$ printenv NOSUCH; echo $?
1
```

`env` は環境変数を変えて、コマンドを実行する。`NAME=値` を並べて変数を足し、`-u NAME` で消し、`-i` ですべてを消す。`-C DIR` はディレクトリを移して実行する。`-S` は文字列を空白で分割して、コマンドと引数にする。シバン（`#!/usr/bin/env -S cmd opt`）で、複数の引数を渡すときに使う。`printenv` は環境変数の値を出す。

`#!/usr/bin/env python3` のシバンは `PATH` から実行ファイルを探すので、実行ファイルの場所が環境で違っていても動く。

## `nice` / `nohup` / `stdbuf`: 優先度、切断後の継続、バッファ

```console
$ nice
0
$ nice -n 5 nice
5
$ nohup sh -c 'echo hi' 2>&1
hi
$ ls nohup.out
ls: cannot access 'nohup.out': No such file or directory
$ stdbuf -oL sh -c 'echo line'
line
```

`nice -n N` は優先度を下げて（`N` が大きいほど低い）実行する。引数なしの `nice` は現在の値を出す。`nohup` は端末が閉じても（`SIGHUP`）終わらないように実行し、標準出力が端末のときは、出力を `nohup.out` に書く。上の例は出力をパイプで受けているので、`nohup.out` は作られず、`hi` はそのまま出る。`stdbuf` は標準入出力のバッファの方式を変える。`-oL` は標準出力を行ごとにする。パイプにつないだとき、出力が遅れて届くのを避けるために使う。

## uutils では

`timeout`、`env`、`nice`、`stdbuf` は、ここに挙げた例で同じ出力になる。uutils の 0.13.0（glibc 版）には `stdbuf` が入っている。

```console
$ timeout 1 sleep 5; echo $?
124
$ timeout --preserve-status 1 sleep 5; echo $?
143
$ env -i sh -c 'env | wc -l'
1
$ env -S 'echo a b'
a b
$ nice -n 5 nice
5
$ stdbuf -oL sh -c 'echo line'
line
```
