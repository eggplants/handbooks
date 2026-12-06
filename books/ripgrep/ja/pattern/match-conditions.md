# `-w` / `-x` / `-v`: 一致の条件を変える

パターンが行のどこかに一致すれば、その行が結果になる。この条件を、単語に限る、行全体に限る、逆にする、の三通りに変えられる。

## `-w`: 単語として一致させる

`task` を探すと、`tasks` や `run_task` の一部にも一致する。単語として独立している `task` だけがほしいときは、`-w`（`--word-regexp`）を付ける。

```console
$ rg -n task src/acme/tasks.py
11:def run_task(name, config=None):
17:            config["tasks"][name]["cmd"], shell=True, timeout=timeout
20:        raise TaskError(f"task {name} timed out after {timeout}s")
25:def list_tasks(config=None):
27:    return sorted(config.get("tasks", {}))
$ rg -nw task src/acme/tasks.py
20:        raise TaskError(f"task {name} timed out after {timeout}s")
```

`-w` を付けたときは、前後の文字が単語を作る文字（英数字、`_`、日本語の文字など）でないところにだけ一致する。`rg` は、パターンを前後の単語境界で囲んだものとして扱う。パターンに `|` が入っていても、全体が囲まれる。

```console
$ rg -nw 'a|time' src/acme/utils.py
1:import time
18:            time.sleep(delay)
```

**日本語の文字はすべて単語を作る文字なので、日本語の文章に `-w` を使っても、ほとんど一致しない。** 日本語の語を探すときの注意は、[「Unicode と日本語の検索」](unicode.md)にある。

## `-x`: 行全体に一致させる

`-x`（`--line-regexp`）は、パターンが行の最初から最後まで一致する行だけを選ぶ。

```console
$ rg -n test Makefile
1:.PHONY: build test clean
6:test:
7:	pytest -q
$ rg -nx 'test:' Makefile
6:test:
```

1 つ目は、`test` を含む 3 行（`.PHONY` の行、ターゲット、`pytest` の行）が一致した。2 つ目は `test:` だけの行 1 つに絞れた。`rg -nx '' Makefile` と空のパターンを渡せば、空行だけを選べる。

## `-v`: 一致しない行を選ぶ

`-v`（`--invert-match`）は、パターンに一致しない行を選ぶ。空行を除いた中身を見たいときに使える。

```console
$ rg -vn '^$' Makefile
1:.PHONY: build test clean
3:build:
4:	python -m build
6:test:
7:	pytest -q
9:clean:
10:	rm -rf build dist
```

`-c` と組み合わせると、一致しない行の数を数える。

```console
$ rg -vc '^$' Makefile
7
```

**`-v` に `-l` を組み合わせても、「パターンを含まないファイル」の一覧にはならない。** `-l` は一致する行を持つファイルを出力するので、`-v -l` は、パターンに一致しない行を 1 行でも持つファイルを出す。`TODO` を含まないファイルがほしいなら、`--files-without-match` を使う。

```console
$ rg -vl TODO src
src/acme/__init__.py
src/acme/server.py
src/acme/config.py
src/acme/utils.py
src/acme/tasks.py
$ rg --files-without-match TODO src
src/acme/__init__.py
src/acme/tasks.py
src/acme/utils.py
```

1 つ目は `TODO` のない行を持つ 5 つのファイルのすべてを出力した。`TODO` を含むファイルにも、そうでない行が必ずある。2 つ目は `TODO` を含まない 3 つのファイルだけを出力した（[「`-c` / `-l` / `--files-without-match` / `-q`: 件数と有無だけを出す」](../output/summary.md)）。
