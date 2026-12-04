# `q` / `Q`: 途中で終了する

`q` は現在の行を出力してから終了する。`Q` は出力せずに終了する。どちらも終了ステータスを数字で指定できる。

```console
$ sed 3q fruits.txt
apple
banana
cherry
$ sed 3Q fruits.txt
apple
banana
```

`head -3` と同じ結果が得られる。巨大なファイルの先頭だけが欲しいとき、`q` を使うと、sed は残りを読まずに終わる。

## 条件に合う最初の行で終える

`q` は正規表現のアドレスと組み合わせられる。

```console
$ sed '/cherry/q' fruits.txt
apple
banana
cherry
$ sed -n '/cherry/{p;q}' fruits.txt
cherry
```

## 終了ステータスを指定する

コマンドの直後に数字を書くと、それが sed の終了ステータスになる。シェルスクリプトの中で、「見つかったか」を知らせるのに使える。

```console
$ sed -n '/cherry/q0;$q1' fruits.txt; echo $?
0
$ sed -n '/zzz/q0;$q1' fruits.txt; echo $?
1
```

2 つ目の例は、最後の行（`$`）まで探しても `zzz` が見つからなかったので、1 で終了した。

**`-i` と `q` を一緒に使うと、ファイルが短くなる。** `-i` は出力をファイルに書き戻すので、`q` で終わった時点でまだ読んでいない行は、ファイルから消える。`Q` なら、`q` が出力するはずだった最後の行も消える。

```console
$ cp fruits.txt f.txt
$ sed -i 2q f.txt
$ cat f.txt
apple
banana
$ cp fruits.txt f.txt
$ sed -i 2Q f.txt
$ cat f.txt
apple
```

ファイルを途中で切り詰めたいときの手段になるが、そうでないなら、`-i` のスクリプトに `q` を使わない。
