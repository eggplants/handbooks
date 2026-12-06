# `xargs` と `sed` で一括置換する

関数 `get_timeout` の名前を、`task_timeout` に変えたい。使っているファイルは複数あり、エディターで 1 つずつ開くのは手間がかかる。`rg` は、ファイルを書き換えない。`rg` で書き換える対象のファイルを見つけ、`sed` で書き換えると、一括で置換できる。

![rg が一致するファイルの一覧を作り、xargs が sed に渡し、sed がファイルを書き換える](../images/rg-sed-pipeline.svg)

## 手順

まず、書き換える対象を確かめる。`-l` は、一致するファイルのパスだけを出力する。

```console
$ rg -l get_timeout
tests/test_config.py
src/acme/config.py
src/acme/tasks.py
```

どの行がどう変わるかは、`-r` で、書き換えのあとの行を、ファイルを触らずに見られる。

```console
$ rg get_timeout -r task_timeout
src/acme/config.py
14:def task_timeout(config, name):

src/acme/tasks.py
4:from .config import task_timeout, load_config
13:    timeout = task_timeout(config, name)

tests/test_config.py
1:from acme.config import task_timeout, load_config
5:    assert task_timeout({}, "build") == 30
11:    assert task_timeout(load_config(path), "build") == 5
```

確かめたら、書き換える。

```console
$ rg -l -0 -w get_timeout | xargs -0 sed -i 's/\bget_timeout\b/task_timeout/g'
```

書き換えたあとは、残っていないこと（終了コード 1）と、変更の範囲を確かめる。

```console
$ rg get_timeout; echo "exit=$?"
exit=1
$ git diff --stat
 src/acme/config.py   | 2 +-
 src/acme/tasks.py    | 4 ++--
 tests/test_config.py | 6 +++---
 3 files changed, 6 insertions(+), 6 deletions(-)
```

## 各部分の説明

- `rg -l -0 -w get_timeout`: `get_timeout` を単語として含むファイルのパスを、NUL で区切って出力する。`-w` は、`get_timeout_ms` のような、別の名前の一部を除く。`-0` は、パスに空白があっても壊れないようにする。
- `xargs -0`: NUL 区切りで、パスを `sed` の引数に並べる。
- `sed -i 's/\bget_timeout\b/task_timeout/g'`: 各ファイルの中で、`get_timeout` を置き換える。`\b` は、単語の境界を表す GNU の `sed` の拡張で、`-w` と同じ目的で使っている。

## 変形と注意

**`sed -i` はファイルを書き換えるので、あらかじめ、Git で変更をコミットしておくか、`-i.bak` でバックアップを残す。** Git のリポジトリなら、書き換えたあとの `git diff` で内容を確認し、問題があれば、`git restore` で戻せる。

macOS や FreeBSD の `sed` は `-i` の直後に、バックアップの拡張子を必要とする。バックアップが要らないときは、空の文字列を渡す（`sed -i '' 's/…/…/g'`）。

パターンに日本語を含めるときは、`-w` を付けないこと。日本語の文字はすべて単語を作る文字とみなされるため、語が助詞などにつながっていると一致しない（[「Unicode と日本語の検索」](../pattern/unicode.md)）。

複数の語を、文脈に応じて置き換えるときや、正規表現の置換が複雑になるときは、`sed` より、`perl -pi -e` や、専用のツールが向いている。Facebook の `fastmod` は `rg` と同じライブラリの一部を使った、一括置換のツールである。
