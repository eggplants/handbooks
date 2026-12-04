# マーカーの間を取り出して差し替える

Markdown の中の、`<!-- BEGIN -->` と `<!-- END -->` で挟まれた部分だけを取り出したい。

```console
$ cat notes.md
# Notes
intro line
<!-- BEGIN -->
first item
second item
<!-- END -->
outro line
$ sed -n '/BEGIN/,/END/p' notes.md
<!-- BEGIN -->
first item
second item
<!-- END -->
```

マーカーの行も含まれている。マーカーを含めない場合は、空の正規表現 `//` を使う。範囲の中では、最後に評価された正規表現（範囲の始まりか終わりのマーカー）が `//` になるので、マーカーの行だけを `!` で外せる。

```console
$ sed -n '/BEGIN/,/END/{//!p}' notes.md
first item
second item
```

## 範囲を別のファイルの中身に差し替える

範囲の始まりの行で `r` を使い、範囲の全体を `d` で消すと、中身を差し替えられる。

```console
$ printf 'new 1\nnew 2\n' > new.txt
$ sed -e '/BEGIN/,/END/{' -e '/BEGIN/r new.txt' -e 'd' -e '}' notes.md
# Notes
intro line
new 1
new 2
outro line
```

マーカーも消えている。`r` は行を出力する時点ではファイルの中身を出さない。サイクルの終わりに出すので、同じサイクルの `d` では消えない。

マーカーを残したいなら、マーカーの行では `b` でスクリプトの末尾へ飛んで、`d` を避ける。

```console
$ sed -e '/BEGIN/r new.txt' -e '/BEGIN/,/END/{/BEGIN/b;/END/b;d' -e '}' notes.md
# Notes
intro line
<!-- BEGIN -->
new 1
new 2
<!-- END -->
outro line
```

**空の正規表現 `//` は直前に書いた正規表現ではなく、最後に実際に使われた正規表現を指す。** 最初の例の `{//!p}` を `r` を挟む形に直して `//!d` と書くと、`END` の行が消える。`END` の行では、`/BEGIN/r` が最後に評価されたので、`//` が `BEGIN` になったからである。

```console
$ sed -e '/BEGIN/,/END/{' -e '/BEGIN/r new.txt' -e '//!d' -e '}' notes.md
# Notes
intro line
<!-- BEGIN -->
new 1
new 2
outro line
```

## 範囲の外だけを残す

```console
$ sed '/BEGIN/,/END/d' notes.md
# Notes
intro line
outro line
```
