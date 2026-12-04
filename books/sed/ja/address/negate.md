# `!`: 条件を反転する

アドレスのあとに `!` を書くと、そのアドレスに合わない行が選ばれる。

```console
$ sed -n '2!p' fruits.txt
apple
cherry
date
elderberry
fig
grape
$ sed '/an/!d' fruits.txt
banana
```

2 番目の例は `an` を含まない行を捨てる。つまり、含む行だけを残すので、`sed -n '/an/p'` と同じ結果になる。範囲にも使える。

```console
$ seq 5 | sed -n '2,4!p'
1
5
$ seq 3 | sed -n '$!p'
1
2
```

`!` の前後の空白は無視される。`2 ! p` も使える。`!` を 2 つ続けて書くことはできない。

```console
$ seq 3 | sed -n '2 ! p'
1
3
$ seq 3 | sed '1!!d'
sed: -e expression #1, char 3: multiple '!'s
```

## `{}` で複数のコマンドをまとめる

アドレスはコマンドを `{ }` で囲んだブロックにも付けられる。ブロックのコマンドはアドレスに合った行でだけ実行される。ブロックの中に、さらにアドレスを書ける。

```console
$ seq 6 | sed -n '2,5{/3/!p}'
2
4
5
$ seq 4 | sed -n '2{p;p}'
2
2
```

1 番目の例は 2 行目から 5 行目のうち、`3` を含まない行を出力する。2 番目の例は 2 行目だけを 2 度出力した。
