# `[tasks]`: `mise.toml` にタスクを書く

[「`mise run`: タスクを実行する」](../basics/run.md)では、`test` と `hello` の二つのタスクを書いた。ここでは、整形の検査とビルドを足し、それらをまとめて実行するタスクを作る。

```toml
[tools]
node = "24"
"npm:prettier" = "3"

[env]
NODE_ENV = "development"

[tasks.test]
description = "Run the tests"
run = "node --test"

[tasks.lint]
description = "Check formatting"
alias = "l"
run = "prettier --check src test"

[tasks.build]
description = "Copy src into dist"
run = [
  "mkdir -p dist",
  "cp src/*.js dist/",
]

[tasks.ci]
description = "Lint, test and build"
depends = ["lint", "test", "build"]
```

## `run`: 実行するコマンド

`run` にはコマンドを一つ書くか、配列で複数書く。配列のコマンドは上から順に実行され、どれかが失敗すると、残りは実行されない。

```console
$ mise run build
[build] $ mkdir -p dist
[build] $ cp src/*.js dist/
```

タスクはどのディレクトリから呼んでも、`mise.toml` のあるディレクトリで実行される。`src/` の中にいても、`mise run build` は同じように動く。呼び出したディレクトリで実行したいときは、タスクに `dir = "{{cwd}}"` と書く。

プロパティが `run` だけのタスクは、一行で書ける。

```toml
[tasks]
test = "node --test"
```

## `description` / `alias`: 説明と別名

`description` は `mise tasks ls` に表示される。

```console
$ mise tasks ls
build  Copy src into dist
ci     Lint, test and build
lint   Check formatting
test   Run the tests
```

`alias` を書くと、短い名前でも実行できる。

```console
$ mise run l
[lint] $ prettier --check src test
Checking formatting...
All matched files use Prettier code style!
```

`prettier` は、このタスクのために `[tools]` に足したものである。タスクが使うツールを `[tools]` に書いておけば、`mise run` が用意する。一つのタスクだけが使うツールは、タスクの `tools` プロパティに書くこともできる（`tools = { "npm:prettier" = "3" }`）。

## `depends`: 先に実行するタスク

`ci` には `run` がなく、`depends` だけがある。`depends` に書いたタスクはそのタスクの前に実行される。

```console
$ mise run ci
[test] $ node --test
[build] $ mkdir -p dist
[lint] $ prettier --check src test
[build] $ cp src/*.js dist/
[build] Finished in 10.0ms
[lint] Checking formatting...
[test] ✔ greet (0.641319ms)
[test] ℹ tests 1
[test] ℹ suites 0
[test] ℹ pass 1
[test] ℹ fail 0
[test] ℹ cancelled 0
[test] ℹ skipped 0
[test] ℹ todo 0
[test] ℹ duration_ms 62.935483
[test] Finished in 97.4ms
[lint] All matched files use Prettier code style!
[lint] Finished in 122.8ms
Finished in 125.5ms
```

三つのタスクは並列に実行される。出力が混ざるので、各行の先頭にタスクの名前が付く。並列に動くので、行の順番は実行するたびに変わる。

**`depends` の配列は実行の順番を表さない。** 互いに依存していないタスクは、同時に実行される。`build` を `test` のあとに実行したいなら、`build` のほうに `depends = ["test"]` と書く。同時に実行する数は `mise run -j 1 ci` のように `-j` で減らせる。

依存の形は `mise tasks deps` で確かめられる。

```console
$ mise tasks deps ci
ci
├── build
├── test
└── lint
```

依存のどれかが失敗すると、依存しているタスクは実行されない。

## 複数のタスクを一度に実行する

依存を書かなくても、コマンドラインで `:::` で区切れば、複数のタスクを並列に実行できる。

```console
$ mise run lint ::: test
```

## タスクに引数を渡す

タスクの名前のあとに書いた引数は、タスクのコマンドの末尾に足される。mise 自身のオプションと紛らわしいときは、`--` で区切る。

```console
$ mise run test -- --test-reporter=dot
[test] $ node --test '--test-reporter=dot'
.
```

`run` が配列のときは、最後のコマンドに足される。引数に名前を付けたり、検証したりする方法は[「`usage`: 引数とフラグを受け取る」](arguments.md)で説明する。

## `env`: タスクだけの環境変数

タスクの `env` に書いた変数はそのタスクにだけ渡る。`[env]` の変数に足される形になる。

```toml
[tasks.test]
description = "Run the tests"
env = { NODE_ENV = "test" }
run = "node --test"
```

タスクの `env` は、そのタスクが依存するタスクには渡らない。

## コマンドでタスクを足す

`mise tasks add` は、`mise.toml` にタスクを書き足す。`--` のあとがコマンドになる。

```console
$ mise tasks add fmt --description "Format the code" -- prettier --write src test
mise task fmt added to ~/src/hello/mise.toml
$ tail -4 mise.toml

[tasks.fmt]
description = "Format the code"
run = "prettier --write src test"
```

## タスクを調べる

`mise tasks info` は、一つのタスクの定義を表示する。どのファイルで定義されているかも分かる。

```console
$ mise tasks info build
Task: build
Description: Copy src into dist
Source: ~/src/hello/mise.toml

Run:
  mkdir -p dist
  cp src/*.js dist/

Usage Spec:
  name build
  bin build
```

存在しないタスクを実行しようとすると、使えるタスクの一覧が表示される。

```console
$ mise run nosuch
mise ERROR no task nosuch found

Available tasks:
  Name   Description
  build  Copy src into dist
  ci     Lint, test and build
  lint   Check formatting
  test   Run the tests
mise ERROR Version: 2026.11.14 linux-x64 (2026-11-24)
mise ERROR Run with --verbose or MISE_VERBOSE=1 for more information
```

引数なしの `mise run` は `default` という名前のタスクを実行する。`default` がなければ、同じ一覧が表示される。
