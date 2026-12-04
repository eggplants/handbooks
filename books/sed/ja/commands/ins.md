# `a` / `i` / `c`: 行の追加と置き換え

`a`（append）は指定した行のあとに、`i`（insert）は前に、`c`（change）は行そのものを、別の文字列に置き換える。

```console
$ seq 3 | sed '2a after'
1
2
after
3
$ seq 3 | sed '2i before'
1
before
2
3
$ seq 3 | sed '2c changed'
1
changed
3
```

`a` `i` `c` に続く文字列はコマンドとの間の空白を取り除いて使われる。行頭の空白を残したいときは、`\` を付ける。

```console
$ seq 3 | sed '2a\  after'
1
2
  after
3
```

## 1 行の書き方と、複数行の書き方

GNU sed は `a text` のように、コマンドと同じ行に文字列を書ける。POSIX の sed は `a\` のあとに改行して文字列を書く形だけを定めている。移植を考えるなら、次の形にする。

```console
$ seq 3 | sed '2i\
inserted'
1
inserted
2
3
```

複数行を追加するには、行末にバックスラッシュを付けて、次の行に続ける。1 行の中では `\n` で改行を入れられる。

```console
$ seq 3 | sed '2a hello\nworld'
1
2
hello
world
3
```

## 最後の行に追加する

`$a` はファイルの末尾に行を足す。

```console
$ seq 3 | sed '$a end'
1
2
3
end
```

## `c`: 範囲に使うと、まとめて 1 つに置き換わる

`c` はアドレスが範囲のとき、範囲の最後で一度だけ、文字列を出力する。範囲の中の行はすべて消える。

```console
$ seq 4 | sed '2,3c changed'
1
changed
4
```

行ごとに置き換えたいときは、`{ }` で囲む。

```console
$ seq 4 | sed '2,3{c changed
}'
1
changed
changed
4
```

## 追加した行は、パターン空間に入らない

`a` で足した文字列はサイクルの終わりに（または次の行を読むときに）出力されるキューに入る。パターン空間には入らないので、あとのコマンドで書き換えられない。

```console
$ seq 3 | sed -e '2a one' -e 's/^/>/'
>1
>2
one
>3
```

`one` には `>` が付かず、`>2` の次に出力されている。

## ブロックの中の `a` は行を改めてから `}` を書く

`a` の引数は行末までを取るので、`sed '/2/{a foo}'` は `foo}` という文字列を追加する命令と読まれ、`{` が閉じていないというエラー（`unmatched '{'`）になる。ブロックの中で使うときは、`}` を改行で分けるか、`-e` で分ける。

```console
$ seq 3 | sed '/2/{a foo}'
sed: -e expression #1, char 0: unmatched '{'
$ seq 3 | sed -e '/2/{a foo' -e '}'
1
2
foo
3
```
