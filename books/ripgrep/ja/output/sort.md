# `--sort` / `--sortr`: 並び順を決める

複数のファイルにまたがる結果の並びは、実行のたびに変わることがある。`rg` は、ファイルを複数のスレッドで並列に検索し、先に終わったファイルの結果から出力するためである。結果の並びを固定するには、並び順を指定する。

```console
$ rg --sort path -c TODO
README.md:1
bin/acme-deploy:1
src/acme/config.py:1
src/acme/server.py:1
web/app.js:1
```

| オプション | 内容 |
|---|---|
| `--sort 基準` | 昇順に並べる |
| `--sortr 基準` | 降順に並べる |

基準には `path`（パス）、`modified`（更新日時）、`accessed`（アクセス日時）、`created`（作成日時）を指定できる。`none` は並べ替えをしない。`accessed` と `created` は OS やファイルシステムによっては使えない。

```console
$ rg --files --sort modified -g 'src/acme/*.py'
src/acme/__init__.py
src/acme/config.py
src/acme/utils.py
src/acme/tasks.py
src/acme/server.py
$ rg --files --sortr modified -g 'src/acme/*.py'
src/acme/server.py
src/acme/tasks.py
src/acme/utils.py
src/acme/config.py
src/acme/__init__.py
```

**並び順を指定すると、`rg` は検索を 1 つのスレッドだけで行う。** 順序を守るには、並列に検索した結果を整える必要があるためである。大きなリポジトリでは検索が遅くなる。小さなリポジトリでは、差に気づかないことが多い。

並び順を固定する必要がなく、速さが大事なときは、指定しない。結果を機械で処理するなら、`rg` の出力を `sort` に渡して並べ替える手もある。
