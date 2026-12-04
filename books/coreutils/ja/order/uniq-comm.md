# `uniq` / `comm` / `join`: 重複と突き合わせ

```console
$ uniq dup.txt
a
b
c
$ uniq -c dup.txt
      2 a
      1 b
      3 c
$ uniq -d dup.txt
a
c
$ uniq -u dup.txt
b
$ printf 'b\na\nb\n' | uniq
b
a
b
$ printf 'b\na\nb\n' | sort | uniq
a
b
```

`uniq` は**隣り合う**同じ行を 1 行にまとめる。離れた同じ行は別と見なすので、`sort` と組み合わせる。`-c` は回数、`-d` は重複した行だけ、`-u` は重複しなかった行だけを出す。`-i` で大文字小文字を無視し、`-f N` で先頭の N 個の列を、`-s N` で先頭の N 文字を比較から外す。

## `comm`: 二つの並べ替え済みファイルを比べる

```console
$ comm s1.txt s2.txt
a
		b
		c
d
	e
$ comm -12 s1.txt s2.txt
b
c
$ comm -23 s1.txt s2.txt
a
d
$ comm -13 s1.txt s2.txt
e
```

`comm` は列 1 に「s1 にだけある行」、列 2 に「s2 にだけある行」、列 3 に「両方にある行」を出す。`-1`、`-2`、`-3` はそれぞれの列を消す。`-12` で共通の行だけ、`-23` で s1 にだけある行になる。

## `join`: 列をキーにして結合する

```console
$ join names.txt places.txt
1 alice tokyo
3 carol kyoto
$ join -a1 names.txt places.txt
1 alice tokyo
2 bob
3 carol kyoto
$ join -v1 names.txt places.txt
2 bob
$ join -a1 -e '-' -o 1.1,1.2,2.2 names.txt places.txt
1 alice tokyo
2 bob -
3 carol kyoto
```

`join` は二つのファイルの先頭の列（結合キー）が等しい行を一つにつなぐ。既定は両方にあるものだけを出す。`-a1` は片方にしかない行も出し、`-v1` は片方にしかない行だけを出す。`-e` は欠けた列を埋める文字、`-o` は出力する列の指定である。キーの列は `-1 N`、`-2 N` で変える。

## uutils では

ここに挙げた例は uutils でも GNU と同じ出力になる。

```console
$ uniq -c dup.txt
      2 a
      1 b
      3 c
$ comm -12 s1.txt s2.txt
b
c
$ join -a1 -e '-' -o 1.1,1.2,2.2 names.txt places.txt
1 alice tokyo
2 bob -
3 carol kyoto
```
