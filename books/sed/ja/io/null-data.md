# `-z`: NUL 区切りのデータを処理する

ふつうの sed は改行を行の区切りとして扱う。ファイル名には改行を含められるので、`find` の結果のような一覧を、改行区切りで処理すると、特殊な名前で壊れる。`-z`（`--null-data`）を付けると、行の区切りが NUL（`\0`）になる。`find -print0` や `sort -z`、`xargs -0` と組み合わせられる。

```console
$ printf 'a\0b\0' | sed -z 's/^/>/' | tr '\0' '\n'
>a
>b
```

## ファイル全体を 1 行として扱う

ふつうのテキストに NUL は入らないので、`-z` を付けると、入力のファイルの全体が 1 行になる。`N` を使ったループの代わりに、複数行にまたがる置換が、そのまま書ける。

```console
$ sed -z 's/\n/,/g' fruits.txt
apple,banana,cherry,date,elderberry,fig,grape,
```

出力の末尾が `,` で終わっているのは、ファイルの最後の改行も置換されたからである。入力の最後に NUL がなかったので、出力にも NUL は付かない。

`^` と `$` はパターン空間全体（ここではファイル全体）の先頭と末尾に一致する。

```console
$ sed -z 's/^/[/;s/$/]/' hello.txt
[hello world
hello sed
goodbye world
]
```

`]` が最後の改行のあとに付いている。

## ファイル名の一覧を安全に処理する

```console
$ printf 'a b.txt\0c.txt\0' | sed -z 's/\.txt$/.md/' | tr '\0' '\n'
a b.md
c.md
```

空白や改行を含むファイル名が、1 つの要素のまま処理される。
