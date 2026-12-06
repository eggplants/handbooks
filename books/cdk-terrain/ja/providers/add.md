# `cdktn provider add`: プロバイダーを足す

プロバイダーを足すときは `cdktn provider add` にプロバイダーの名前を渡す。名前は `random`、`kreuzwerker/docker` のように、名前だけか、`名前空間/名前` の形で書く。名前空間を省くと `hashicorp` になる。複数をまとめて渡してもよい。

```console
$ cd ~
$ mkdir providers-demo
$ cd providers-demo
$ cdktn init --template=typescript --local --project-name=providers-demo --project-description="provider examples" --target=opentofu --enable-crash-reporting=false --enable-usage-telemetry=false --providers local --from-terraform-project=no
[2026-12-07T07:16:44.521] [INFO] default - Package installed.
$ cdktn provider add random
[2026-12-07T07:16:46.533] [INFO] default - Checking whether pre-built provider exists for the following constraints:
  provider: random
  version : latest
  language: typescript
  cdktn   : 0.25.1

[2026-12-07T07:16:47.717] [INFO] default - Found pre-built provider.
Adding package @cdktn/provider-random @ 16.0.0
[2026-12-07T07:16:47.725] [INFO] default - Installing package @cdktn/provider-random @ 16.0.0 using npm.
[2026-12-07T07:16:48.457] [INFO] default - Package installed.
```

ログから分かるとおり、`cdktn provider add` は、まずビルド済みのパッケージがあるかを調べる。`@cdktn/provider-random` が見つかったので、npm でプロジェクトに入れた。パッケージのバージョンの `16.0.0` はプロバイダー本体（`random` の 3.9.1）とは別の番号である。プロジェクトの `package.json` には、パッケージのバージョンが、範囲指定を付けずに（`"15.0.0"` のように）書かれる。

**`cdktn provider add` は、`node_modules` から `devDependencies` を消す。** `cdktn` が `NODE_ENV` を `production` にして動くので、そこから呼ばれる `npm install` が `typescript`、`jest`、`tsx` を外す。`provider add` のあとで `npm install` を実行すると、元に戻る。`cdktn init` のテンプレートは `NODE_ENV=development` を設定して依存を入れているので、`init` ではこの問題が起きない。

## バージョンを指定する

`@` に続けて、プロバイダーのバージョン制約を書く。制約に含まれる `>` はシェルのリダイレクトとして解釈されるので、引用符で囲む。

```console
$ cdktn provider add "null@~>3.2"

[2026-12-07T07:16:51.587] [INFO] default - Found pre-built provider.
Adding package @cdktn/provider-null @ 16.0.0
[2026-12-07T07:16:51.594] [INFO] default - Installing package @cdktn/provider-null @ 16.0.0 using npm.
[2026-12-07T07:16:52.330] [INFO] default - Package installed.
```

制約は `null` プロバイダー本体のバージョンに対するものである。`cdktn` は、制約を満たすプロバイダーを含むビルド済みのパッケージを探して、見つかったもののうち最新のものを入れる。

指定したバージョンのビルド済みのパッケージが見つからないときは、ローカルにバインディングを生成する。`time` の 0.9.1 を指定してみる。

```console
$ cdktn provider add "time@0.9.1"
[2026-12-07T07:16:54.262] [INFO] default - Checking whether pre-built provider exists for the following constraints:
  provider: time
  version : 0.9.1
  language: typescript
  cdktn   : 0.25.1

[2026-12-07T07:16:55.484] [INFO] default - Pre-built provider does not exist for the given constraints.
[2026-12-07T07:16:55.485] [INFO] default - Adding local provider registry.opentofu.org/hashicorp/time with version constraint 0.9.1 to cdktf.json
Local providers have been updated. Running cdktn get to update...

Generated typescript constructs in the output directory: .gen
```

`Pre-built provider does not exist for the given constraints.` と表示され、`cdktf.json` にプロバイダーが書かれて、`cdktn get` が実行された。ローカルに生成したバインディングは、ビルド済みのパッケージとは別の場所に置かれる。

```console
$ jq .terraformProviders cdktf.json
[
  "hashicorp/time@0.9.1"
]
$ ls .gen/providers
time
```

## `--force-local`: ビルド済みがあっても生成する

ビルド済みのパッケージは、バージョンごとに、含んでいるプロバイダーのバージョンが決まっている。プロバイダーの新しいバージョンを、パッケージの更新を待たずに使いたいときは、`--force-local` を付けて、ローカルに生成する。

```console
$ cdktn provider add --force-local archive
[2026-12-07T07:16:58.640] [INFO] default - Adding local provider registry.opentofu.org/hashicorp/archive with version constraint undefined to cdktf.json
Local providers have been updated. Running cdktn get to update...

Generated typescript constructs in the output directory: .gen
$ jq .terraformProviders cdktf.json
[
  "hashicorp/time@0.9.1",
  "hashicorp/archive@~> 2.8"
]
```

バージョンを指定しなかったのに、`archive` に `~> 2.8` のような制約が付く。`cdktn` が、そのときの最新のバージョンから、末尾のパッチ番号を除いた制約を作るからである。生成されたコードは `.gen/providers/archive/` に置かれ、アプリケーションからは相対パスで読み込む。ビルド済みのパッケージはパッケージ名で読み込む。

```ts
import { DataArchiveFile } from "./.gen/providers/archive/data-archive-file"; // ローカルに生成した場合
import { Pet } from "@cdktn/provider-random/lib/pet"; // ビルド済みのパッケージの場合
```

## レジストリは `targetVersions` で決まる

ローカルのバインディングを作るとき、`cdktn` はプロバイダーのスキーマをレジストリから取得する。`targetVersions` に OpenTofu だけが書かれているプロジェクトでは、OpenTofu のレジストリ（`registry.opentofu.org`）を使う。それ以外は Terraform のレジストリ（`registry.terraform.io`）を使う。`providers-demo` は `--target=opentofu` で作ったので、`cdktn get` の取得先は OpenTofu のレジストリになる。
