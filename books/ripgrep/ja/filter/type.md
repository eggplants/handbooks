# `-t` / `-T`: ファイルタイプで絞る

`-g '*.py'` のような glob を、何度も書くことがある。`-t`（`--type`）は、よく使う glob の組み合わせに名前を付けたファイルタイプを、名前で指定する。

```console
$ rg --files -t py
src/acme/__init__.py
src/acme/config.py
src/acme/server.py
src/acme/tasks.py
src/acme/utils.py
tests/test_config.py
tests/test_tasks.py
$ rg --files -t md
README.md
docs/architecture.md
docs/ja/guide.md
```

`-T`（`--type-not`）は、そのタイプを除く。`-t` と `-T` は何度でも繰り返せる。

```console
$ rg --files -T py -T md -T js -T css -T html
Makefile
acme.toml
assets/blob.dat
assets/logo.png
bin/acme-deploy
data/access.txt.bz2
data/access.txt.gz
data/access.txt.xz
data/access.txt.zst
data/big.txt
data/users.csv
docs/spec.pdf
legacy/crlf.txt
legacy/eucjp.txt
legacy/sjis.txt
legacy/utf16.txt
```

`-tpy` のように、名前を `-t` の直後に続けても書ける。

## `--type-list`: タイプの一覧

`rg` には、200 を超えるタイプが最初から入っている。一覧は `--type-list` で見られる。1 つのタイプに、複数の拡張子や、特別なファイル名が含まれる。

```console
$ rg --type-list | rg '^(py|js|md|markdown|toml):'
js: *.cjs, *.js, *.jsx, *.mjs, *.vue
markdown: *.markdown, *.md, *.mdown, *.mdwn, *.mdx, *.mkd, *.mkdn
md: *.markdown, *.md, *.mdown, *.mdwn, *.mdx, *.mkd, *.mkdn
py: *.py, *.pyi
toml: *.toml, Cargo.lock
```

`md` と `markdown` のように、同じ glob に 2 つの名前が付いているタイプもある。

## 拡張子のないファイル

タイプはファイルの名前にだけ当てはめる。ファイルの中身（`#!/bin/sh` のようなシバン）は見ない。そのため、`bin/acme-deploy` のように拡張子のないシェルスクリプトは、`-t sh` に含まれない。

```console
$ rg --files -t sh; echo "exit=$?"
exit=1
```

## `all`: どれかのタイプに入るファイル

`-t all` は、どれかのタイプに属するファイルを、`-T all` は、どのタイプにも属さないファイルを、それぞれ指す。タイプが付いていないファイルを探すときに使う。

```console
$ rg --files -T all
assets/blob.dat
assets/logo.png
bin/acme-deploy
```

`assets/` のバイナリ 2 つと、拡張子のないスクリプトが並んだ。これは、`-t` を使った検索ではそもそも対象にならないファイルである。

## 存在しない名前

存在しないタイプの名前を指定すると、エラーで終わる。

```console
$ rg -t foo x; echo "exit=$?"
rg: unrecognized file type: foo
exit=2
```

名前の綴りは `--type-list` で確かめる。
