# 行番号と `$`

行番号は `N` の形で指定する。

```console
$ sed -n '3p' fruits.txt
cherry
$ sed '3d' fruits.txt | head -4
apple
banana
date
elderberry
```

最後の行は `$` で指す。入力の行数が分からなくても、最後の行を選べる。

```console
$ sed -n '$p' fruits.txt
grape
```

## `$` は複数のファイルをつないだ最後の行

複数のファイルを渡したとき、sed はそれらを一続きの入力として扱う。行番号は通しで数えられ、`$` が指すのは、最後のファイルの最後の行だけである。

```console
$ sed -n '$p' fruits.txt hello.txt
goodbye world
$ sed -n '1p' fruits.txt hello.txt
apple
```

ファイルごとに行番号を数えなおし、`$` もファイルごとの最後の行にしたいときは、`-s` を付ける。

```console
$ sed -sn '$p' fruits.txt hello.txt
grape
goodbye world
$ sed -sn '1p' fruits.txt hello.txt
apple
hello world
```

## `first~step`: 一定の間隔で選ぶ

`first~step` は first 行目から、step 行おきの行を選ぶ。奇数行や偶数行を選ぶのに便利である。

```console
$ seq 10 | sed -n '1~2p'
1
3
5
7
9
$ seq 10 | sed -n '2~3p'
2
5
8
```

`first` に 0 を書くと、step の倍数の行（`0~4` なら 4 行目、8 行目、…）になる。

```console
$ seq 10 | sed -n '0~4p'
4
8
```

`first~step` は GNU sed の拡張である。POSIX には含まれず、`--posix` を付けるとエラーになる。
