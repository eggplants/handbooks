# コマンドは上から順に実行される

スクリプトに複数のコマンドを書くと、sed は 1 行ごとに、書いた順にそれを実行する。前のコマンドで書き換えた結果が、次のコマンドの入力になる。

```console
$ echo 'cat' | sed 's/cat/dog/;s/dog/bird/'
bird
$ echo 'cat' | sed 's/dog/bird/;s/cat/dog/'
dog
```

最初の例は `cat` が `dog` になり、続けて `dog` が `bird` になった。順番を入れ替えた 2 番目の例は、`dog` が見つからないまま `cat` が `dog` になる。

## `;` / `-e` / 改行でコマンドを区切る

コマンドは `;` か改行で区切る。`-e` を何度も指定して並べても同じである。

```console
$ echo 'cat' | sed -e 's/cat/dog/' -e 's/dog/bird/'
bird
$ echo 'cat' | sed 's/cat/dog/
s/dog/bird/'
bird
```

## `d` と `D` は残りのコマンドを実行せずに次のサイクルへ進む

`d` はパターン空間を捨てて、そこでサイクルを終える。そのあとのコマンドは実行されない。

```console
$ sed -e '/banana/d' -e 's/a/A/' fruits.txt | head -3
Apple
cherry
dAte
```

`banana` の行は捨てられたので、2 番目の `s` は実行されていない。`apple` は `Apple` に、`date` は `dAte` に置換されている。

## 実行の様子を見る

何が起きているかが分からなくなったときは、`--debug` を付ける。sed が内部で整えたスクリプトと、サイクルごとのパターン空間の変化が出力される。

```console
$ echo 'hello' | sed --debug 's/l/L/g;/x/d'
SED PROGRAM:
  s/l/L/g
  /x/ d
INPUT:   'STDIN' line 1
PATTERN: hello
COMMAND: s/l/L/g
MATCHED REGEX REGISTERS
  regex[0] = 2-3 'l'
PATTERN: heLLo
COMMAND: /x/ d
END-OF-CYCLE:
heLLo
```

先頭の `SED PROGRAM:` は sed が解釈したスクリプトである。`/x/d` が `/x/ d` と、アドレスとコマンドを分けた形に整えられている。`INPUT:` は何行目を読んだか、`PATTERN:` はそのときのパターン空間、`COMMAND:` は実行しようとしているコマンドである。最後の `END-OF-CYCLE:` のあとに、自動出力の結果が出る。`s` が一致したときは、`MATCHED REGEX REGISTERS` に、一致した範囲（`2-3` は先頭を 0 として数えたバイト位置の 2 から 3 の手前まで、つまり 3 文字目の `l`）と文字列が出る。

`COMMAND: /x/ d` のあとに `END-OF-CYCLE:` が続くのは、パターン空間に `x` がなく、`d` が実行されなかったからである。
