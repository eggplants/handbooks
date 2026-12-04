# `wc` / `od`: 数える、バイト列を読む

```console
$ wc access.log
 12 120 957 access.log
$ wc -l -w -c access.log
 12 120 957 access.log
$ wc -L access.log
82 access.log
$ wc mix.txt
 2  3 28 mix.txt
$ wc -m mix.txt
18 mix.txt
```

`wc` は行数、語数、バイト数をこの順に出す。`-l` は行、`-w` は語、`-c` はバイト、`-m` は文字、`-L` は最も長い行の表示幅を出す。日本語は、バイト数と文字数が異なる（`こんにちは` は 15 バイト、5 文字）。

複数のファイルを渡すと、最後に合計の行が付く。

```console
$ wc -l access.log mix.txt
 12 access.log
  2 mix.txt
 14 total
$ cat access.log mix.txt | wc -l
14
$ wc -l < access.log
12
$ wc --files0-from=<(printf 'access.log\0mix.txt\0') -l
12 access.log
2 mix.txt
14 total
```

ファイル名を出したくないときは、`wc -l < file` のように標準入力から読ませる。`--files0-from` は`find -print0` の出力のように、NUL で区切ったファイル名を読む。

## `od`: バイト列を読む

`od` はファイルの中身を、8 進、16 進、文字などの形で並べる。

```console
$ printf 'Hello\n\tworld\n' | od -c
0000000   H   e   l   l   o  \n  \t   w   o   r   l   d  \n
0000015
$ printf 'Hello\n' | od -An -tx1
 48 65 6c 6c 6f 0a
$ printf 'こんにちは\n' | od -An -tx1
 e3 81 93 e3 82 93 e3 81 ab e3 81 a1 e3 81 af 0a
$ printf 'AB' | od -An -tu1
  65  66
```

`-c` は文字、`-t x1` は 1 バイトずつ 16 進で表示する。`-A n` は左端のオフセットの表示を消す。`-t u1` は10 進の符号なし整数である。

`od` は POSIX で定められたコマンドで、`xxd` のような追加のパッケージを入れなくても使える。

## uutils では

ここに挙げた例は uutils でも GNU と同じ出力になる。

```console
$ wc -l -w -c access.log
 12 120 957 access.log
$ wc -L access.log
82 access.log
$ wc -m mix.txt
18 mix.txt
$ printf 'Hello\n\tworld\n' | od -c
0000000   H   e   l   l   o  \n  \t   w   o   r   l   d  \n
0000015
$ printf 'こんにちは\n' | od -An -tx1
 e3 81 93 e3 82 93 e3 81 ab e3 81 a1 e3 81 af 0a
```
