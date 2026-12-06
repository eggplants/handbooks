# `--files` / `--in`: 検索対象の一覧を扱う

検索せずに、どのファイルが検索の対象になるかだけを知りたいことがある。逆に、検索するファイルを、ほかのコマンドで先に絞り込みたいこともある。`--files` は一覧を出し、`--in` は一覧を受け取る。

## `--files`: 検索の対象を一覧する

`--files` を付けると、`rg` はファイルを検索せず、検索の対象になるファイルのパスを出力する。パターンは渡さない。`-g`、`-t`、`-u` などの絞り込みはそのまま効く。

```console
$ rg --files -t py
src/acme/__init__.py
src/acme/config.py
src/acme/server.py
src/acme/tasks.py
src/acme/utils.py
tests/test_config.py
tests/test_tasks.py
```

並びは実行のたびに変わりうる。固定するには `--sort path` を付ける。`--sortr path` は逆順にする（[「`--sort` / `--sortr`: 並び順を決める」](../output/sort.md)）。

```console
$ rg --files --sort path -g '*.py'
src/acme/__init__.py
src/acme/config.py
src/acme/server.py
src/acme/tasks.py
src/acme/utils.py
tests/test_config.py
tests/test_tasks.py
```

一覧はバイナリファイルも含む。バイナリは中身を読むまで見分けられないためである（[「自動の絞り込み」](automatic.md)）。

パスに空白や改行が含まれていても安全に扱うには、`-0`（`--null`）で NUL 区切りにして、`xargs -0` に渡す。

```console
$ rg --files -0 | xargs -0 wc -l | tail -1
 40333 total
```

## `--in`: パスの一覧を渡す

`--in` は、検索するパスを、1 行に 1 つ書いたファイルから受け取る。パスを引数に並べたのと同じ扱いになる。`-` を渡すと、標準入力から読む。

```console
$ printf 'src/acme/tasks.py\nweb/app.js\n' > list.txt
$ rg --in list.txt -n 'time|TODO'
web/app.js
11:// TODO: show the elapsed time of each task

src/acme/tasks.py
2:import time
4:from .config import get_timeout, load_config
13:    timeout = get_timeout(config, name)
14:    started = time.time()
17:            config["tasks"][name]["cmd"], shell=True, timeout=timeout
20:        raise TaskError(f"task {name} timed out after {timeout}s")
21:    # FIXME: log the elapsed time somewhere
22:    return result.returncode, time.time() - started
$ git ls-files '*.py' | rg --in - -c def
tests/test_tasks.py:2
tests/test_config.py:2
src/acme/utils.py:2
src/acme/tasks.py:2
src/acme/config.py:2
src/acme/server.py:2
```

2 つ目のコマンドは、Git が管理する `.py` のファイルだけを、検索の対象にした。`rg` の絞り込みとは別の基準で対象を決めたいときに使える。

名前を渡したファイルと同じで、`--in` で渡したパスには、`.gitignore` や隠しファイルの規則が働かない。

```console
$ printf '.env\n' | rg --in - SECRET
1:SECRET_KEY=not-a-real-secret
```

`--in0` は、区切りを改行ではなく NUL にしたオプションである。ファイル名に改行が入る場合でも、NUL 区切りの出力と組み合わせて使える。

```console
$ git ls-files -z '*.py' | rg --in0 - -c def
tests/test_tasks.py:2
src/acme/tasks.py:2
tests/test_config.py:2
src/acme/config.py:2
src/acme/utils.py:2
src/acme/server.py:2
```
