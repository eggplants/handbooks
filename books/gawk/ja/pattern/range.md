# 範囲パターン: 開始行から終了行までを選ぶ

`memo.txt` には `BEGIN` から `END` までの範囲に、取り出したいメモが書かれている。「この行からあの行まで」を選ぶのが、範囲パターンである。

```console
$ cat memo.txt
# header
BEGIN
first line
second line
END
tail line
BEGIN
third line
END
```

## `開始, 終了`: 二つの条件で囲む

カンマで区切った二つのパターンを書くと、一つ目が真になった行から、二つ目が真になる行までが選ばれる。両端の行も含まれる。範囲が終わると、次に一つ目が真になる行から、また始まる。

```console
$ gawk '/BEGIN/,/END/' memo.txt
BEGIN
first line
second line
END
BEGIN
third line
END
```

両端の行を除きたいときは、アクションの中で判定する。

```console
$ gawk '/BEGIN/,/END/ { if ($0 !~ /BEGIN|END/) print }' memo.txt
first line
second line
third line
```

## 行番号で範囲を決める

開始と終了のパターンは、どちらも式でよい。行番号なら、`NR` を使う。

```console
$ gawk 'NR == 2, NR == 3 { print NR ": " $0 }' memo.txt
2: BEGIN
3: first line
```

複数のファイルを渡すときは、`FNR` を使えば、ファイルごとの行番号で範囲を決められる。

## 開始と終了が同じ行になるとき

開始のパターンと終了のパターンが同じ行で真になると、その 1 行だけが範囲になる。

```console
$ gawk '/BEGIN/,/BEGIN/' memo.txt
BEGIN
BEGIN
```

## 注意: 終了が来ないと、最後まで続く

終了のパターンが一度も真にならなければ、範囲は入力の終わりまで続く。

```console
$ gawk '/line/,/nothing-matches/ { n++ } END { print n, "lines selected" }' memo.txt
7 lines selected
```

この例の `/line/` は `first line` の行で真になる。そのあとに終了の条件が真になる行はないので、`memo.txt` の残りがすべて選ばれる。
