# `test` / `expr`: 条件を判定する、計算する

```console
$ test -f file.txt; echo $?
0
$ test -d file.txt; echo $?
1
$ test -e nosuch; echo $?
1
$ test -s data.txt && echo 'not empty'
not empty
$ test -s file.txt || echo 'empty'
empty
$ test -r file.txt -a -w file.txt; echo $?
0
$ [ -d dir ] && echo 'dir'
dir
```

`test` は式の真偽を終了ステータスで返す。真なら 0、偽なら 1 である。`[` は `test` と同じコマンドで、最後の引数に `]` が必要である。ファイルの種類は `-f`（通常のファイル）、`-d`（ディレクトリ）、`-e`（存在）、`-L`（シンボリックリンク）、`-s`（空でない）、権限は `-r`、`-w`、`-x`、新しさは `-nt` と `-ot` で調べる。

## 文字列と数の比較

```console
$ test "abc" = "abc"; echo $?
0
$ test "abc" != "abd"; echo $?
0
$ test -z ""; echo $?
0
$ test -n "x"; echo $?
0
$ test 10 -gt 9; echo $?
0
$ test 10 \> 9; echo $?
1
$ test "10" \> "9"; echo $?
1
```

文字列は `=`、`!=`、`-z`（空）、`-n`（空でない）で、数は `-eq`、`-ne`、`-lt`、`-le`、`-gt`、`-ge` で比べる。**`\>` は数の比較ではなく、辞書順の文字列比較になる。** 上の最後の二つの例はどちらも偽（1）になる。文字列 `10` は先頭の文字 `1` が `9` より辞書順で前なので、`9` より小さいと判定されるからである。

**変数が空になりうるときは、必ず引用符で囲む。** 引用符がないと、空の変数が展開されて消え、`test = x` という式になる。`test` はこれを式の誤りとして、終了ステータス 2 で終わる。

```console
$ v=''; test $v = x; echo $?
test: missing argument after ‘x’
2
$ v=''; test "$v" = x; echo $?
1
```

## `expr`: 整数の計算と文字列の処理

```console
$ expr 3 + 4
7
$ expr 10 / 3
3
$ expr 10 % 3
1
$ expr 3 \* 4
12
$ expr length "hello"
5
$ expr substr "hello" 2 3
ell
$ expr "hello world" : 'hello \(.*\)'
world
$ expr 5 = 5
1
```

`expr` は整数の計算と、文字列の処理（`length`、`substr`、`index`、`:` による正規表現の照合）をする。`*` はシェルが展開しないよう、`\*` と書く。式の結果が 0 または空のとき、終了ステータスは 1 になる。これは `set -e` と組み合わせたときに、思わぬ中断を起こす。

```console
$ expr 1 - 1; echo $?
0
1
$ expr 1 - 1 || echo 'failed'
0
failed
```

シェルの組み込みである `$(( ))` でも整数計算ができ、終了ステータスの問題がないので、整数計算にはこちらを使う。`expr` が必要になるのは、`:` による照合など、`$(( ))` にない機能のときである。

## `true` / `false`: 常に成功する、常に失敗する

`true` は常に 0、`false` は常に 1 を返す。`while true; do ...; done` の無限ループや、`cmd || true` のようにエラーを無視するときに使う。

## uutils では

ここに挙げた例は uutils でも GNU と同じ出力になる。

```console
$ test 10 \> 9; echo $?
1
$ expr 3 \* 4
12
$ expr "hello world" : 'hello \(.*\)'
world
$ expr substr "hello" 2 3
ell
$ [ -d dir ] && echo 'dir'
dir
```
