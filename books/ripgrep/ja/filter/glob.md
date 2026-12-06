# `-g` / `-G` / `--iglob`: glob で絞る

自動の絞り込みのほかに、コマンドラインで、検索するファイルを glob で絞れる。`-g`（`--glob`）は、`.gitignore` と同じ規則の glob を受け取る。

```console
$ rg --files -g '*.py'
tests/test_config.py
tests/test_tasks.py
src/acme/__init__.py
src/acme/config.py
src/acme/server.py
src/acme/tasks.py
src/acme/utils.py
```

glob はシェルに展開されないよう、シングルクォートで囲む。

## `!` で除外する

glob の先頭に `!` を付けると、一致するファイルを除外する。`-G`（`--glob-not`）は、同じ意味を、`!` を書かずに指定する。

```console
$ rg --files -g '*.py' -g '!tests/'
src/acme/__init__.py
src/acme/config.py
src/acme/server.py
src/acme/tasks.py
src/acme/utils.py
$ rg --files -G '*.py' | wc -l
23
```

2 つ目は `.py` 以外のファイルの数を数えた。

## glob の書き方

| glob | 意味 |
|---|---|
| `*.py` | 名前が `.py` で終わるファイル（どの深さでも） |
| `tests/` | `tests` という名前のディレクトリ |
| `src/**/*.py` | `src` の下の `.py` ファイル（どの深さでも） |
| `{src,tests}/*.py` | `src` か `tests` の直下の `.py` ファイル |
| `!*.md` | `.md` を除く |

ディレクトリの中身をすべて指定するときは、`foo` ではなく `foo/**` と書く。`foo` はディレクトリの名前にしか一致せず、その下のファイルには一致しないためである。

## 重なったときは後ろが勝つ

glob が複数あるとき、あとに書いたものが優先される。`-g '!*.py' -g '*.py'` は `.py` を含め、`-g '*.py' -g '!*.py'` は `.py` を除く。

```console
$ rg --files -g '!*.py' -g '*.py'
src/acme/__init__.py
src/acme/server.py
src/acme/config.py
src/acme/tasks.py
src/acme/utils.py
tests/test_config.py
tests/test_tasks.py
$ rg --files -g '*.py' -g '!*.py'
```

**除外ではない glob が 1 つでもあると、検索されるのは、いずれかの除外ではない glob に一致するファイルだけになる。** `-g '*.py'` を指定するだけで、`.py` 以外のファイルがすべて外れるのは、このためである。`!` だけで書いた glob は除外する対象を足すだけで、ほかのファイルには影響しない。

## 無視ファイルより優先される

`-g` で指定した glob は無視ファイルの規則より優先される。`*.log` は `.gitignore` で無視されているが、`-g` で指定すれば検索される。隠しファイルも同じである。

```console
$ rg --files -g '*.log'
logs/app.log
$ rg --files -g '.env'
.env
```

**無視されているディレクトリの中を `-g` で検索するには、ディレクトリそのものにも一致させる必要がある。** `rg` はディレクトリの名前を先に判定して、無視されていれば中に入らないためである。`build/` は無視されているので、`build/*` だけでは中に入らない。

```console
$ rg --files -g 'build/*'
$ rg --files -g 'build' -g 'build/*'
build/bundle.js
```

無視ファイルの規則をまとめて外すほうが簡単なこともある（`--no-ignore -g 'build/*'`）。

## `--iglob`: 大文字と小文字を区別しない

`-g` は大文字と小文字を区別する。`--iglob` は、区別せずに一致させる。`--glob-case-insensitive` を付けると、すべての glob が区別しなくなる。

```console
$ rg --files -g '*.PY'; echo "exit=$?"
exit=1
$ rg --files --iglob '*.PY'
tests/test_config.py
tests/test_tasks.py
src/acme/__init__.py
src/acme/config.py
src/acme/server.py
src/acme/tasks.py
src/acme/utils.py
```
