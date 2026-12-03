# `--filter` / `-r`: 対象のプロジェクトを選ぶ

ワークスペースで `pnpm build` と打ったとき、ビルドされるのはカレントディレクトリのプロジェクトだけである。すべてのプロジェクトでスクリプトを動かすには `-r`（`--recursive`）を付け、一部のプロジェクトを選ぶには `--filter`（`-F`）を付ける。

## `-r`: すべてのプロジェクトで実行する

```console
$ pnpm -r build
packages/logger build$ echo building @acme/logger
packages/greet build$ echo building @acme/greet
packages/logger build: building @acme/logger
packages/logger build: Done
packages/greet build: building @acme/greet
packages/greet build: Done
apps/web build$ echo building @acme/web
apps/cli build$ echo building @acme/cli
apps/web build: building @acme/web
apps/web build: Done
apps/cli build: building @acme/cli
apps/cli build: Done
```

行頭にプロジェクトのディレクトリが付く。pnpm は依存の向きに沿って順番を決めるので、`@acme/greet` と `@acme/logger` のビルドが終わってから、それを使う `@acme/cli` と `@acme/web` のビルドが始まる。依存関係のないプロジェクトどうしは並列に動くので、同じ段の中の行の順番は実行するたびに変わる。

ルートのプロジェクトは `-r` の対象に入らない。ルートにもスクリプトがあり、それも動かしたいなら `--include-workspace-root` を付ける。`build` という名前のスクリプトを持たないプロジェクトは飛ばされる。

依存の順番を無視してすべてを同時に動かすなら、`--parallel` を付ける。`dev` や `watch` のように終わらないスクリプトを並べるときに使う。

## `--filter`: プロジェクトを選ぶ

`--filter` にはプロジェクトの名前を渡す。`*` を使ったパターンも書ける。

```console
$ pnpm --filter @acme/cli start alice
$ node index.js alice
[acme] hello, alice
```

名前の前後に `...` を付けると、依存関係をたどって選ぶ範囲を広げられる。

![@acme/cli... は cli とその依存を、...@acme/greet は greet とそれに依存するものを選ぶ](../images/filter.svg)

`<名前>...` は、そのプロジェクトと、それが依存するプロジェクトを選ぶ。`@acme/cli` をビルドする前に、必要なライブラリもビルドしたいときに使う。

```console
$ pnpm --filter "@acme/cli..." build
packages/greet build$ echo building @acme/greet
packages/logger build$ echo building @acme/logger
packages/greet build: building @acme/greet
packages/greet build: Done
packages/logger build: building @acme/logger
packages/logger build: Done
apps/cli build$ echo building @acme/cli
apps/cli build: building @acme/cli
apps/cli build: Done
```

`...<名前>` は、そのプロジェクトと、それに依存するプロジェクトを選ぶ。ライブラリを直したあと、影響を受けるアプリも含めてテストしたいときに使う。

```console
$ pnpm --filter "...@acme/greet" build
packages/greet build$ echo building @acme/greet
packages/greet build: building @acme/greet
packages/greet build: Done
apps/cli build$ echo building @acme/cli
apps/web build$ echo building @acme/web
apps/cli build: building @acme/cli
apps/cli build: Done
apps/web build: building @acme/web
apps/web build: Done
```

| 書き方 | 選ばれるもの |
|---|---|
| `<名前>` | そのプロジェクト。`@acme/*` のようなパターンも書ける |
| `<名前>...` | そのプロジェクトと、それが依存するもの |
| `<名前>^...` | それが依存するものだけ（そのプロジェクトは含めない） |
| `...<名前>` | そのプロジェクトと、それに依存するもの |
| `...^<名前>` | それに依存するものだけ |
| `./<パターン>` | ディレクトリのパターンに当たるプロジェクト（`"./packages/*"`） |
| `!<セレクター>` | 選んだものから除く |
| `[<Git の参照>]` | その参照から変更のあったプロジェクト（`"[main]"`） |

`--filter` は何度でも書け、選ばれたものを合わせた集合が対象になる。シェルが `...` や `!` や `[` を解釈しないように、引用符で囲んでおくとよい。

## 変更のあったプロジェクトだけを選ぶ

`[<Git の参照>]` は、その参照から変更されたファイルを含むプロジェクトを選ぶ。プルリクエストの CI で、変えたところに関係するプロジェクトだけをビルドしたりテストしたりするのに使う。`packages/logger` だけを変えたブランチで試す。

```console
$ git diff --name-only main
packages/logger/index.js
$ pnpm --filter "[main]" build
$ echo building @acme/logger
building @acme/logger
$ pnpm --filter "...[main]" build
$ echo building @acme/logger
building @acme/logger
$ echo building @acme/cli
building @acme/cli
```

`...[main]` は、変更のあったプロジェクトに依存するプロジェクトも選ぶ。`@acme/logger` を使っている `@acme/cli` もビルドされた。

## `pnpm exec` も対象にできる

`-r` と `--filter` は `pnpm run` のほか、`pnpm exec`、`pnpm add`、`pnpm update`、`pnpm list` など、多くのコマンドに付けられる。

```console
$ pnpm -r exec pwd
/home/alice/acme/packages/greet
/home/alice/acme/packages/logger
/home/alice/acme/apps/web
/home/alice/acme/apps/cli
```

ワークスペースのルートで `pnpm add` を実行すると、どのプロジェクトに足すつもりかを確かめるために、pnpm はエラーにする。

```console
$ pnpm add -D prettier
Error: ERR_PNPM_ADDING_TO_ROOT

  × Running this command will add the dependency to the workspace root, which might not be what you want - if you really meant it, make it explicit by running this command again with the -w flag (or --workspace-root). If you don't want to see this warning anymore, you may set the ignore-workspace-root-check setting to true.
```

ルートに足したいなら、`-w`（`--workspace-root`）を付ける（`pnpm add -w -D prettier`）。`-w` を付ければ、どのディレクトリにいても、ルートの `package.json` に書かれる。
