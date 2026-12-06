# `rg` とはなにか

ripgrep はディレクトリを再帰的にたどって、正規表現に一致する行を探し出すコマンドラインツールである。コマンド名は `rg` で、`grep` に近い使い心地を持ちながら、Git のリポジトリを検索する場面に合わせた初期設定を備えている。

## 開発の場所とライセンス

作者は Andrew Gallant（GitHub のアカウント名は BurntSushi）で、開発は <https://github.com/BurntSushi/ripgrep> で行われている。実装は Rust である。ライセンスは Unlicense と MIT のどちらかを選べる二重ライセンスで、リポジトリの `COPYING` に書かれている。

## 初期設定が検索の範囲を決める

`rg` の初期設定は検索の範囲を二つの意味で絞っている。一つは、引数にディレクトリを渡さなくても、カレントディレクトリ以下を再帰的に検索することである。もう一つは、人が読む対象ではないファイルを、自動で検索から外すことである。外れるのは、`.gitignore` などの無視ファイルに載っているもの、隠しファイル（名前が `.` で始まるもの）、バイナリファイル、シンボリックリンクの先になる。

検索の対象になるファイルは、`--files` で一覧できる。`acme` リポジトリで、`find` が見つけるファイルの数と比べてみる。

```console
$ find . -type f | wc -l
107
$ rg --files | wc -l
30
$ rg --files
Makefile
README.md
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
docs/architecture.md
docs/ja/guide.md
docs/spec.pdf
legacy/crlf.txt
legacy/eucjp.txt
legacy/sjis.txt
legacy/utf16.txt
web/app.js
web/index.html
web/style.css
tests/test_config.py
tests/test_tasks.py
src/acme/tasks.py
src/acme/utils.py
src/acme/server.py
src/acme/config.py
src/acme/__init__.py
vendor/lib.js
```

`find` が数えたファイルには `.git/` の中身や、`build/`、`node_modules/`、`logs/` の下のファイルも含まれる。`rg --files` の一覧に残ったのは、`.gitignore` に載っていないファイルと、隠れていないファイルである。`.github/workflows/ci.yml` が一覧に見当たらないのは、隠しディレクトリにあるからである。一覧には `assets/logo.png` のようなバイナリも載っている。バイナリのファイルは開いて中身を読んだ時点で検索から外れるためで、ディレクトリをたどる段階では見分けられない。

ここで外れたものを検索の対象に戻す方法は、[「自動の絞り込み」](../filter/automatic.md)から説明する。

## 正規表現と文字コード

`rg` は Rust の正規表現ライブラリ（regex クレート）で検索する。この正規表現エンジンには、先読みと後方参照がない。その代わり、最悪の場合でも、実行時間が入力の長さに比例する範囲に収まる。先読みや後方参照が必要なときは、`-P` で PCRE2 に切り替える（[「`-P`: 先読みと後方参照を使う」](../pattern/pcre2.md)）。

Unicode は常に有効で、`\w` は日本語の文字にも一致する。ロケールの設定（`LANG` や `LC_ALL`）には従わない。ファイルは UTF-8 として扱い、UTF-16 は、先頭に BOM（バイト順マーク）があれば自動で変換する。そのほかの文字コードは `-E` で指定すれば検索できる（[「`-E`: UTF-8 以外の文字コードを検索する」](../encoding/encoding.md)）。

## `grep` との使い分け

`rg` は `grep` の完全な置き換えではない。POSIX の規格には従っておらず、`grep` のすべてのオプションを持っているわけでもない。どの環境にも入っていて、同じ動作をすることを前提にするシェルスクリプトには、`grep` のほうが向く。

一方、ソースコードのリポジトリを検索するときは、`rg` の初期設定が手間を省く。`.gitignore` に従うので、除外するディレクトリを自分で指定しなくてよい。UTF-8 の日本語を含むファイルも、ロケールの設定を気にせず検索できる。`grep` から移るときの対応表は[「`grep` / `git grep` から移る」](../recipes/from-grep.md)にまとめた。
