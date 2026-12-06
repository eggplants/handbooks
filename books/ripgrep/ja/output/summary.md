# `-c` / `-l` / `--files-without-match` / `-q`: 件数と有無だけを出す

一致した行の中身は要らず、数や、どのファイルにあるかだけを知りたいことがある。出力の形を変えるオプションは、1 つのコマンドに 1 つだけ効く。

| オプション | 内容 |
|---|---|
| `-c`、`--count` | ファイルごとに、一致した行の数を出す |
| `--count-matches` | ファイルごとに、一致した部分の数を出す |
| `-l`、`--files-with-matches` | 一致した行を持つファイルのパスを出す |
| `--files-without-match` | 一致した行を持たないファイルのパスを出す |
| `-q`、`--quiet` | 何も出さず、終了コードだけで知らせる |

## `-c` と `--count-matches`

`-c` は、一致した行の数を出す。1 行に複数の一致があっても、1 つと数える。`--count-matches` は、一致した部分の数を出す。

```console
$ rg -c TODO
README.md:1
bin/acme-deploy:1
src/acme/config.py:1
src/acme/server.py:1
web/app.js:1
$ rg -c e src/acme/utils.py
13
$ rg --count-matches e src/acme/utils.py
34
```

`-o` と `-c` を組み合わせると、`--count-matches` と同じ意味になる。`-v` と `--count-matches` の組み合わせでは、一致しない部分の数が存在しないので、`-c` として扱われる。

一致する行がなかったファイルは、初期設定では出力されない。`--include-zero` を付けると、0 と出力される。

```console
$ rg -c --include-zero TODO src
src/acme/__init__.py:0
src/acme/config.py:1
src/acme/server.py:1
src/acme/utils.py:0
src/acme/tasks.py:0
```

## `-l`: ファイルの名前だけを出す

```console
$ rg -l TODO
README.md
bin/acme-deploy
web/app.js
src/acme/config.py
src/acme/server.py
```

出力を `xargs` に渡すときは、`-0` と組み合わせると、空白を含むパスも安全に扱える（[「`xargs` と `sed` で一括置換する」](../recipes/replace-files.md)）。

## `--files-without-match`: 一致がないファイルを出す

`TODO` を含まないファイルの一覧は、`--files-without-match` で得られる。`-v -l` の組み合わせではない点に注意する（[「`-w` / `-x` / `-v`: 一致の条件を変える」](../pattern/match-conditions.md)）。

```console
$ rg --files-without-match TODO src
src/acme/__init__.py
src/acme/tasks.py
src/acme/utils.py
```

## `-q`: 有無だけを知る

`-q` は何も出力せず、終了コードだけで、一致の有無を知らせる。シェルの `if` に使える（[「終了コード」](../basics/exit-status.md)）。
