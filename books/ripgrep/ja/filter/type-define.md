# `--type-add` / `--type-clear`: ファイルタイプを定義する

最初から入っているタイプに、使いたい組み合わせがないときは、自分で定義する。`--type-add` に `名前:glob` の形で渡すと、その名前のタイプが、この 1 回の実行だけで使える。

```console
$ rg --type-add 'web:*.{html,css,js}' --files -tweb
vendor/lib.js
web/app.js
web/index.html
web/style.css
```

glob は何度でも足せる。1 つのタイプに複数の glob を渡すときは、`--type-add` を繰り返すか、`{}` で束ねる。

```console
$ rg --type-add 'conf:*.toml' --type-add 'conf:Makefile' --files -t conf
Makefile
acme.toml
```

## `include:` で既存のタイプをまとめる

既にあるタイプを束ねるには、`名前:include:タイプ,タイプ` と書く。

```console
$ rg --type-add 'src:include:py,js' --files -t src
vendor/lib.js
tests/test_tasks.py
tests/test_config.py
src/acme/__init__.py
src/acme/config.py
src/acme/server.py
src/acme/tasks.py
src/acme/utils.py
web/app.js
```

## glob はファイル名に当てはめられる

タイプの glob はファイルの名前（ディレクトリを除いた部分）に当てはめられる。`bin/*` のようにパスを含む glob は効かない。拡張子のない `acme-deploy` を 1 つのタイプにしたいなら、名前だけを書く。

```console
$ rg --type-add 'deploy:acme-deploy' --files -t deploy
bin/acme-deploy
```

パスで絞りたいときは、タイプではなく `-g` を使う（[「`-g` / `-G` / `--iglob`: glob で絞る」](glob.md)）。

## `--type-clear`: タイプの定義を空にする

`--type-clear` は、タイプに入っている glob をすべて取り除く。取り除いたあとで `--type-add` を使えば、定義を置き換えられる。

```console
$ rg --type-clear py --type-add 'py:*.py' --type-list | rg '^py:'
py: *.py
```

`py` タイプから、`*.pyi` が外れた。

## 定義を残すには

`--type-add` が効くのは、その 1 回のコマンドだけで、`rg` はタイプの定義をどこにも保存しない。毎回使いたいときは、シェルの alias にするか、設定ファイルに書く（[「`RIPGREP_CONFIG_PATH`: 設定ファイルを読み込む」](../config/rc-file.md)）。
