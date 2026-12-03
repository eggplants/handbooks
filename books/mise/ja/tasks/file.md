# ファイルタスク: スクリプトをタスクにする

`run` に書くスクリプトが十行を超えてくると、TOML の文字列の中では扱いにくくなる。エディターはシェルスクリプトとして色を付けてくれず、ShellCheck もかけられない。そういうタスクはファイルに分ける。

## `mise-tasks/` にスクリプトを置く

プロジェクトの `mise-tasks/` ディレクトリに置いた実行可能なファイルは、ファイルの名前がそのままタスクの名前になる。

```sh
#!/usr/bin/env bash
#MISE description="Print a greeting"
#USAGE arg "<name>" help="Who to greet"
#USAGE flag "-s --shout" help="Upper-case the greeting"
msg="Hello, ${usage_name}!"
if [ "${usage_shout:-false}" = "true" ]; then
  msg="${msg^^}"
fi
echo "$msg"
```

これを `mise-tasks/greet` として保存し、実行権限を付ける（`chmod +x mise-tasks/greet`）。実行権限のないファイルは、タスクの一覧に出ない。

```console
$ mise run greet alice
[greet] $ ~/src/hello/mise-tasks/greet alice
Hello, alice!
```

## `#MISE`: コメントに設定を書く

TOML タスクのプロパティは、ファイルタスクでは `#MISE` で始まるコメントに書く。`#MISE` のあとは TOML の一行と同じ書き方である。

```sh
#MISE description="Build the CLI"
#MISE alias="b"
#MISE depends=["lint", "test"]
#MISE env={NODE_ENV = "production"}
```

`#USAGE` で始まるコメントは引数の定義で、[「`usage`: 引数とフラグを受け取る」](arguments.md)で説明する。

## シバンで言語を選ぶ

ファイルタスクは一行目のシバンに書いたプログラムで実行される。bash に限らない。Node.js で書いたタスクは、次のようになる。コメントの記号が違う言語では、`//MISE` のように、その言語のコメントの中に書く。

```js
#!/usr/bin/env node
//MISE description="Apply database migrations"
console.log(`migrating with node ${process.version}`);
```

このタスクを動かす `node` は `[tools]` の Node.js である。`mise run` が `PATH` を整えてからスクリプトを起動するので、シバンの `env node` はプロジェクトのバージョンを見つける。

## サブディレクトリでタスクをまとめる

`mise-tasks/` の下にディレクトリを作ると、ディレクトリの名前とファイルの名前を `:` でつないだものが、タスクの名前になる。上の Node.js のスクリプトを `mise-tasks/db/migrate` に置く。

```console
$ ls -R mise-tasks
mise-tasks:
db
greet

mise-tasks/db:
migrate
$ mise tasks ls
build       Copy src into dist
ci          Lint, test and build
db:migrate  Apply database migrations
fmt         Format the code
greet       Print a greeting
lint        Check formatting
test        Run the tests
$ mise run db:migrate
[db:migrate] $ ~/src/hello/mise-tasks/db/migrate
migrating with node v24.22.3
```

TOML タスクとファイルタスクは、一つの一覧に並ぶ。`db:` や `test:` のように接頭辞をそろえておくと、`mise run 'test:*'` のように、ワイルドカードでまとめて実行できる。

## タスクを置けるディレクトリ

`mise-tasks/` のほかに、`.mise-tasks/`、`mise/tasks/`、`.mise/tasks/`、`.config/mise/tasks/` も、既定でタスクのディレクトリとして読まれる。別の場所を使いたいときは、`[task_config]` の `includes` に書く。書くと、既定のディレクトリは読まれなくなる。

```toml
[task_config]
includes = ["scripts/tasks"]
```

**同じ名前のタスクを、`mise.toml` と `mise-tasks/` の両方に定義しない。** どちらが使われるかを覚えておく必要が生まれ、片方を直しても動きが変わらない、という混乱のもとになる。

## グローバルなタスク

グローバル設定の `[tasks]` と、`~/.config/mise/tasks/` に置いたファイルタスクは、どのディレクトリからでも実行できる。プロジェクトをまたいで使う自分用のスクリプトを、ここに置ける。プロジェクトに同じ名前のタスクがあれば、プロジェクトのものが使われる。
