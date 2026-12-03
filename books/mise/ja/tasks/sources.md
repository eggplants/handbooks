# `sources` / `outputs`: 変わったときだけ実行する

ビルドやコード生成のように時間のかかるタスクは、入力が変わっていなければ実行したくない。`make` が、ファイルの更新時刻を比べて再ビルドを省くのと同じことを、mise のタスクでもできる。

## 入力と出力を宣言する

タスクに、入力のファイル（`sources`）と出力のファイル（`outputs`）を書く。

```toml
[tasks.bundle]
description = "Concatenate src into dist/bundle.js"
sources = ["src/**/*.js"]
outputs = ["dist/bundle.js"]
run = "mkdir -p dist && cat src/*.js > dist/bundle.js"
```

一度めは実行され、二度めは省かれる。

```console
$ mise run bundle
[bundle] $ mkdir -p dist && cat src/*.js > dist/bundle.js
$ mise run bundle
[bundle] sources up-to-date, skipping
```

`sources` のファイルを変えると、また実行される。

```console
$ touch src/greet.js
$ mise run bundle
[bundle] $ mkdir -p dist && cat src/*.js > dist/bundle.js
```

mise は `sources` に一致するファイルの一覧と、それぞれの大きさと更新時刻を、タスクが成功したときに記録している。次の実行ではそれと比べて変わっていれば実行する。`outputs` のファイルがなくなっていれば、`sources` が変わっていなくても実行される。

タスクを定義している設定ファイルも、入力に数えられる。`mise.toml` を編集すると、別のタスクを直しただけでも、`sources` を持つタスクはもう一度実行される。

## `--force`: 省かずに実行する

入力が変わっていなくても実行したいときは、`--force` を付ける。

```console
$ mise run --force bundle
[bundle] $ mkdir -p dist && cat src/*.js > dist/bundle.js
```

**`--force` は、タスクの名前より前に書く。** `mise run bundle --force` と書くと、`--force` はタスクへの引数として扱われ、mise は実行を省く。`--force` を付けると、そのタスクの依存も省かれずに実行される。

## 依存の中でも省かれる

`sources` を持つタスクはほかのタスクの依存として呼ばれたときにも、同じように省かれる。

```toml
[tasks.slow]
run = "sleep 1 && echo done"
depends = ["bundle"]
```

```console
$ mise run slow
[bundle] sources up-to-date, skipping
[slow] $ sleep 1 && echo done
done
Finished in 1.01s
```

`ci` のように多くのタスクをまとめるタスクでは、変わっていない部分が飛ばされるので、二度めからの実行が短くなる。

## `sources` に書くもの

`sources` にはそのタスクの結果を左右するファイルをすべて書く。ソースコードのほかに、ビルドの設定ファイルや、依存を固定するロックファイルも入力である。書き漏らすと、変えたのにタスクが省かれる、ということが起こる。

```toml
[tasks.bundle]
sources = ["src/**/*.js", "package.json", "package-lock.json"]
outputs = ["dist/bundle.js"]
```

`outputs` を書かずに `sources` だけを書くこともできる。その場合、mise は、前回の実行のあとに `sources` が変わったかどうかだけで判断する。リンターのように、出力のファイルがないタスクに使える。

## `mise watch`: ファイルが変わるたびに実行する

`mise watch` は、タスクを実行したあと、`sources` のファイルを見張り、変わるたびにタスクを実行し直す。

```console
$ mise watch bundle
```

ファイルの監視には watchexec を使う。入っていなければ、`mise use -g watchexec` で入れられる。見張られるのは、指定したタスクと、その依存の `sources` である。`sources` を持つタスクが一つもなければ、カレントディレクトリ全体が見張られる。

テストを書いているあいだ `mise watch test` を動かしておく、という使い方ができる。止めるには Ctrl-C を押す。
