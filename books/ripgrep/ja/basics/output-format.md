# 端末とパイプで出力の形が変わる

同じ `rg TODO` が端末に出すときとパイプに流すときで、違う形で出力する。端末では人が読みやすいように、ファイルごとにまとめた見出しと行番号を付ける。パイプの先では、後続のコマンドが行を処理しやすいように、1 行に 1 件の `パス:行の中身` にする。

```console
$ rg TODO
README.md
15:TODO: document the server mode.

web/app.js
11:// TODO: show the elapsed time of each task

bin/acme-deploy
7:# TODO: roll back on failure

src/acme/server.py
28:    # TODO: shut down gracefully on SIGTERM

src/acme/config.py
8:    # TODO: support the ACME_CONFIG environment variable
$ rg TODO | cat
README.md:TODO: document the server mode.
bin/acme-deploy:# TODO: roll back on failure
src/acme/config.py:    # TODO: support the ACME_CONFIG environment variable
src/acme/server.py:    # TODO: shut down gracefully on SIGTERM
web/app.js:// TODO: show the elapsed time of each task
```

2 番目の出力には、行番号がない。`cat` に流したため、出力先が端末ではなくなったからである。

| | 端末に出力 | パイプやファイルに出力 |
|---|---|---|
| ファイルごとの見出し | あり | なし（`パス:行` の形） |
| 行番号 | あり | なし |
| 色 | あり | なし |

![同じ検索結果の、端末に出すときの形と、パイプに流すときの形](../images/tty-vs-pipe.svg)

## 形を指定する

三つの違いはそれぞれ専用のオプションで固定できる。

| オプション | 内容 |
|---|---|
| `--heading` / `--no-heading` | ファイルごとの見出しを付ける、付けない |
| `-n` / `-N` | 行番号を付ける、付けない |
| `--color=always` / `--color=never` | 色を付ける、付けない |

パイプに流した先でも行番号を使いたいなら、`-n` を付ける。

```console
$ rg -n TODO | cat
README.md:15:TODO: document the server mode.
bin/acme-deploy:7:# TODO: roll back on failure
src/acme/config.py:8:    # TODO: support the ACME_CONFIG environment variable
src/acme/server.py:28:    # TODO: shut down gracefully on SIGTERM
web/app.js:11:// TODO: show the elapsed time of each task
```

端末に出しているときに、`grep -rn` のような 1 行形式で見たいなら、`--no-heading` を付ける。

```console
$ rg --no-heading TODO
README.md:15:TODO: document the server mode.
src/acme/config.py:8:    # TODO: support the ACME_CONFIG environment variable
src/acme/server.py:28:    # TODO: shut down gracefully on SIGTERM
bin/acme-deploy:7:# TODO: roll back on failure
web/app.js:11:// TODO: show the elapsed time of each task
```

`-p`（`--pretty`）は、色、見出し、行番号をまとめて有効にする。`less -R` のような、色を表示できるページャーにパイプするときに使う。

## ファイル名が付く条件

ファイル名を表示するかどうかは、検索する対象の数で決まる。ディレクトリを検索するか、パスを 2 つ以上渡したときは表示する。ファイルを 1 つだけ検索するときと、標準入力を検索するときは表示しない。

```console
$ rg TODO README.md
15:TODO: document the server mode.
$ rg TODO README.md bin/acme-deploy
bin/acme-deploy
7:# TODO: roll back on failure

README.md
15:TODO: document the server mode.
```

`-H`（`--with-filename`）と `-I`（`--no-filename`）で、この判断を上書きできる。`-H` は、ファイルが 1 つのときもファイル名を出す。

```console
$ rg -H TODO README.md
README.md
15:TODO: document the server mode.
```

## 標準入力だけを検索するときの行番号

端末に出していても、標準入力だけを検索するときは行番号が付かない。パイプラインの途中で使われることが多いためで、続くコマンドが行番号を処理しなくて済む。必要なら `-n` を付ける。

```console
$ cat README.md | rg TODO
TODO: document the server mode.
$ cat README.md | rg -n TODO
15:TODO: document the server mode.
```
