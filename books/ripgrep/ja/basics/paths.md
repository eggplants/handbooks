# 検索先: ファイル、ディレクトリ、標準入力

検索する場所はパターンのあとにパスとして渡す。ファイルでもディレクトリでもよく、複数を並べられる。

```console
$ rg TODO src bin/acme-deploy
bin/acme-deploy
7:# TODO: roll back on failure

src/acme/config.py
8:    # TODO: support the ACME_CONFIG environment variable

src/acme/server.py
28:    # TODO: shut down gracefully on SIGTERM
```

ディレクトリを渡すと、その下を再帰的にたどる。ファイルを渡すと、そのファイルだけを検索する。

## パスを省いたとき

パスを省くと、`rg` は次の順に、検索する場所を決める。

1. 標準入力がパイプかファイルにつながっていれば、標準入力を検索する。
2. そうでなければ（標準入力が端末のときなど）、カレントディレクトリ以下を検索する。

![パスを省いたときの検索先の決まり方: 標準入力がパイプかファイルなら標準入力、それ以外ならカレントディレクトリ](../images/stdin-or-dir.svg)

ほかのコマンドの出力を渡すときは、パイプの先に `rg` を置くだけでよい。

```console
$ cat README.md | rg TODO
TODO: document the server mode.
```

`-` をパスにしても、標準入力を検索する。

```console
$ echo hi | rg hi -
hi
```

**標準入力がパイプにつながっていると、パスなしの `rg` はディレクトリではなく標準入力を検索する。** パイプの途中のコマンドや、標準入力を何かにつないで起動されるスクリプトで、ディレクトリを検索するつもりの `rg TODO` が何も出力しなくなる。標準入力に流れてきた内容に `TODO` がなければ、結果は空になり、エラーにもならない。

```console
$ echo hi | rg TODO; echo "exit=$?"
exit=1
```

ディレクトリを検索するつもりなら、`.` を明示する。

```console
$ echo hi | rg TODO .
./README.md
15:TODO: document the server mode.

./bin/acme-deploy
7:# TODO: roll back on failure

./src/acme/config.py
8:    # TODO: support the ACME_CONFIG environment variable

./src/acme/server.py
28:    # TODO: shut down gracefully on SIGTERM

./web/app.js
11:// TODO: show the elapsed time of each task
```

標準入力が端末のときと、`/dev/null` につながっているときは、パスなしの `rg` がカレントディレクトリを検索する。ファイルからのリダイレクトは、ファイルの内容が標準入力になる。

```console
$ rg TODO < README.md
TODO: document the server mode.
```

## 名前を渡したファイルは絞り込みの対象外

`.env` は `.gitignore` に載っているので、ディレクトリを検索しても読まれない。

```console
$ rg SECRET
$ rg SECRET .
```

ところがファイルの名前を直接渡すと検索される。

```console
$ rg SECRET .env
1:SECRET_KEY=not-a-real-secret
```

**名前を直接渡したファイルは、`.gitignore` や隠しファイルの規則で外れない。** 絞り込みの規則はディレクトリをたどる途中で見つけたファイルにだけ適用される。隠しディレクトリ `.github` の中身もディレクトリそのものを渡せば検索できる。

```console
$ rg checkout .github
.github/workflows/ci.yml
7:      - uses: actions/checkout@v4
$ rg checkout
```

2 番目のコマンドは何も出力しない。同じ `checkout` が `.github` の下にあるのにである。

## パスの表示

結果に表示されるパスは渡したパスの書き方をそのまま引き継ぐ。`src` を渡せば `src/acme/...`、`./src` を渡せば `./src/acme/...`、`.` を渡せば `./...` になる。パスを省いたときは、カレントディレクトリの下の相対パスで表示される。
