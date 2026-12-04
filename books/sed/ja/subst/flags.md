# フラグ: 置換の範囲と挙動を変える

`s` の最後の `/` のあとに、フラグを書く。複数のフラグを並べて書ける。

## `g`: すべての一致を置き換える

`g` を付けると、行の中のすべての一致を置き換える。

```console
$ echo 'aaa' | sed 's/a/b/g'
bbb
```

## 数字: N 番目の一致だけを置き換える

数字を書くと、N 番目に一致した部分だけを置き換える。

```console
$ echo 'aaaa' | sed 's/a/b/3'
aaba
```

数字と `g` を組み合わせると、N 番目以降のすべてを置き換える。

```console
$ echo 'aaaa' | sed 's/a/b/2g'
abbb
```

## `p`: 置換した行を出力する

`p` は置換が起きたときに、パターン空間を出力する。`-n` と組み合わせると、置換が起きた行だけを出力できる。

```console
$ sed -n 's/apple/APPLE/p' fruits.txt
APPLE
```

## `I` / `i`: 大文字小文字を区別しない

`I` を付けると、大文字と小文字を区別しない。小文字の `i` も同じ働きをする。

```console
$ echo 'Hello' | sed 's/hello/X/I'
X
```

## `M` / `m`: 複数行モード

`N` コマンドなどで、パターン空間に複数の行が入っているとき、`M` を付けると `^` と `$` が、各行の先頭と末尾に一致する。ふつうは、パターン空間全体の先頭と末尾にしか一致しない。

```console
$ printf 'a\nb\n' | sed 'N;s/^b/X/'
a
b
$ printf 'a\nb\n' | sed 'N;s/^b/X/M'
a
X
```

`M` を付けたあとでも、パターン空間全体の先頭は `` \` ``、末尾は `\'` で表せる。

## `w file`: 置換した行をファイルに書く

`w` に続けてファイル名を書くと、置換が起きた行をそのファイルに書く。

```console
$ sed -n 's/an/AN/w out.txt' fruits.txt
$ cat out.txt
bANana
```

ファイル名は、行の終わりまでが全部ファイル名になる。そのため、`w` を使ったフラグのあとには `;` で別のコマンドを続けられない。`/dev/stdout` を指定すると、標準出力に書く。

## `e`: 置換結果をコマンドとして実行する

`e` は置換のあとのパターン空間をシェルのコマンドとして実行し、その出力でパターン空間を置き換える。

```console
$ echo 'x' | sed 's/x/echo yo/e'
yo
```

外部のコマンドを実行するので、信頼できない入力には使わない。`--sandbox` を付けると、`e` を含むスクリプトは実行前に拒否される。

```console
$ echo 'x' | sed --sandbox 's/x/echo yo/e'
sed: -e expression #1, char 13: e/r/w commands disabled in sandbox mode
```
