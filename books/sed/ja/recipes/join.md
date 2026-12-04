# 継続行を 1 行につなぐ

Makefile や設定ファイルの長い行は、行末のバックスラッシュで、次の行に続く。この継続行を、1 行にまとめたい。

```console
$ cat build.mk
CFLAGS = -O2 \
  -Wall \
  -g
LDFLAGS = -lm
$ sed -e ':a' -e '/\\$/N; s/\\\n//; ta' build.mk
CFLAGS = -O2   -Wall   -g
LDFLAGS = -lm
```

`:a` はラベルである。行末が `\` のとき（`/\\$/`）、`N` で次の行を足して、`\` と改行を取り除く（`s/\\\n//`）。取り除けたら（`ta`）、ラベル `a` に戻って、また行末を調べる。

続く行頭の空白はそのまま残る。取り除きたいなら、置換を `s/\\\n *//` にする。

```console
$ sed -e ':a' -e '/\\$/N; s/\\\n *//; ta' build.mk
CFLAGS = -O2 -Wall -g
LDFLAGS = -lm
```

## すべての行をカンマでつなぐ

継続行ではなく、ファイルの全行を、1 行にまとめたいなら、`-z` が短い。

```console
$ sed -z 's/\n/,/g;s/,$/\n/' fruits.txt
apple,banana,cherry,date,elderberry,fig,grape
```

最後の `s/,$/\n/` で、ファイル末尾のカンマを、改行に戻した。

## 2 行ずつを 1 行にまとめる

`N` で次の行を足して、改行を置き換える。

```console
$ sed 'N;s/\n/ /' hello.txt
hello world hello sed
goodbye world
```

行数が奇数のとき、最後の行は `N` の位置で出力されて終わる（[「`n` / `N` / `D` / `P`: 複数行を扱う」](../hold/multiline.md)）。
