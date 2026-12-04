# `printf` / `echo` / `seq` / `shuf`: 出力を作る

```console
$ printf '%s\n' hello world
hello
world
$ printf '%5d|%-5d|%05d\n' 42 42 42
   42|42   |00042
$ printf '%.2f\n' 3.14159
3.14
$ printf '%x %o %c\n' 255 8 A
ff 10 A
$ printf '%s=%s\n' a 1 b 2
a=1
b=2
$ printf 'no newline'; echo
no newline
$ printf '%b\n' 'a\tb'
a	b
$ printf '%s\n' 'a b' 'c d' | wc -l
2
```

`printf` は書式（`%s` は文字列、`%d` は整数、`%f` は小数、`%x` は 16 進）に従って出力する。引数が書式より多ければ、書式を繰り返し使う。`echo` と違って、末尾の改行を自動では付けない。

**`echo -n` と `echo -e` は実装によって動作が違う。** スクリプトで移植性を保つには、`printf` を使う。coreutils の `echo` は`-n`、`-e`、`-E` を受け付ける。

```console
$ echo -n 'no newline'; echo
no newline
$ echo -e 'a\tb'
a	b
$ echo 'a\tb'
a\tb
$ echo -- -n
-- -n
```

## `seq`: 数列

```console
$ seq 3
1
2
3
$ seq 2 4
2
3
4
$ seq 1 2 9
1
3
5
7
9
$ seq 5 -1 1 | tr '\n' ' '; echo
5 4 3 2 1 
$ seq -s, 1 5
1,2,3,4,5
$ seq -w 8 11
08
09
10
11
$ seq -f 'file%02g.txt' 1 3
file01.txt
file02.txt
file03.txt
$ seq 0 0.5 2
0.0
0.5
1.0
1.5
2.0
```

`seq 終了`、`seq 開始 終了`、`seq 開始 増分 終了` の 3 つの形がある。`-s` は区切り文字、`-w` は桁をそろえて 0 で埋める、`-f` は `printf` 形式の書式である。小数も扱える。`for i in $(seq 1 10)` はシェルの `{1..10}` と違って、変数を使った範囲（`seq 1 "$n"`）を書ける。

## `shuf`: ランダムに並べる

```console
$ seq 5 | shuf --random-source=<(yes) | tr '\n' ' '; echo
2 1 3 4 5 
$ seq 10 | shuf -n 3 | wc -l
3
$ shuf -e red green blue --random-source=<(yes) | tr '\n' ' '; echo
green red blue 
$ shuf -i 1-100 -n 1 | grep -cE '^[0-9]+$'
1
```

`shuf` は行をランダムに並べ替える。`-n N` は N 行だけ、`-e` は引数を行として、`-i LO-HI` は範囲の整数を、`-r` は重複を許してサンプリングする。結果は毎回変わるので、実行例の再現には `--random-source` で乱数の元を固定する。

## `yes` / `tee` / `basename` / `dirname` / `readlink`: 繰り返す、分岐する、パスを扱う

```console
$ yes | head -n 3
y
y
y
$ yes 'y/n?' | head -n 2
y/n?
y/n?
$ echo hello | tee out.txt | tr a-z A-Z; cat out.txt
HELLO
hello
$ echo more | tee -a out.txt >/dev/null; cat out.txt
hello
more
$ basename /home/alice/work/file.tar.gz
file.tar.gz
$ basename /home/alice/work/file.tar.gz .gz
file.tar
$ dirname /home/alice/work/file.tar.gz
/home/alice/work
$ realpath ../work/./out.txt
/home/alice/work/out.txt
$ realpath -m /no/such/path
/no/such/path
$ readlink -f ../work/out.txt
/home/alice/work/out.txt
```

`yes` は指定の文字列を無限に出力し、確認の応答を自動化する。`tee` は標準入力を、ファイルと標準出力の両方へ出す。`-a` は追記である。`basename` はパスの最後の要素を、`dirname` は残りを取り出す。`realpath` と `readlink -f` はシンボリックリンクや `.`、`..` をたどって、絶対パスにする。`realpath -m` は存在しないパスも受け付ける。

## uutils では

ここに挙げた例は uutils でも GNU と同じ出力になる。

```console
$ printf '%5d|%-5d|%05d\n' 42 42 42
   42|42   |00042
$ printf '%b\n' 'a\tb'
a	b
$ seq -f 'file%02g.txt' 1 3
file01.txt
file02.txt
file03.txt
$ seq 0 0.5 2
0.0
0.5
1.0
1.5
2.0
$ echo -e 'a\tb'
a	b
$ basename /home/alice/work/file.tar.gz .gz
file.tar
$ realpath -m /no/such/path
/no/such/path
```
