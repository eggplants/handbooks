# GitHub Actions で使う

CI の設定にはたいてい、ツールのバージョンがもう一度書かれている。ワークフローの `node-version: 24` と、手元の `mise.toml` の `node = "24"`。片方だけを上げて、CI だけが古いバージョンで動いていた、という事故が起こる。CI でも `mise.toml` を読めば、バージョンを書く場所は一つになる。

## ワークフローを書く

GitHub Actions には、公式のアクション `jdx/mise-action` がある。mise をインストールし、チェックアウトしたリポジトリの `mise.toml` に書かれたツールをインストールする。

```yaml
name: ci

on:
  pull_request:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: jdx/mise-action@v5
      - run: mise run test
```

`mise run test` は、[「`mise run`: タスクを実行する」](../basics/run.md)で定義したタスクである。手元で実行するのと同じコマンドが、CI でも動く。CI では、シェルへの組み込みはいらない。`mise run` と `mise exec` がツールと環境変数を用意する。

`mise-action` は、既定で、インストールしたツールをキャッシュし、shim のディレクトリを `PATH` に足し、`[env]` の環境変数をあとのステップに渡す。

## ワークフローを生成する

`mise generate github-action` は、ワークフローのひな形を出力する。Git リポジトリの中で実行する。

```console
$ mise generate github-action --task=test
name: ci

on:
  workflow_dispatch:
  pull_request:
  push:
    tags: ["*"]
    branches: ["main"]

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  ci:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@v7
      - uses: jdx/mise-action@v5
      - run: mise run test

```

`--write` を付けると、`.github/workflows/ci.yml` に保存される。`--task` を省くと、`ci` というタスクを実行するワークフローになる。コミットする前に、トリガーとアクションのバージョンを見直す。

## ロックファイルで固定する

CI のランナーは毎回まっさらな状態から始まる。`mise.toml` に `node = "24"` とだけ書かれていれば、ランナーは実行のたびに、その日の最新の 24 系を選ぶ。昨日は通ったテストが、何も変えていないのに今日は落ちる、ということが起こりうる。

ロックファイルをコミットしておけば、どの実行でも同じバージョンが入る。ランナーのプラットフォームを含めて作る。

```console
$ mise lock --platform linux-x64,macos-arm64
```

リポジトリに `mise.lock` があると、`mise-action` は自動で `mise install --locked` を実行する。ロックファイルに記録のないツールがあれば、インストールは失敗する。

mise 自身のバージョンも固定したいときは、アクションの `version` に指定する。

```yaml
      - uses: jdx/mise-action@v5
        with:
          version: 2026.11.14
```

## CI では設定が信頼される

mise は CI で動いていることを環境変数 `CI` などから判断し、すべての設定ファイルを信頼されたものとして扱う。`mise trust` を実行する必要はない。確認を求める場面でも、すべて「はい」として進む。

その分、フォークからのプルリクエストのように、他人が書いた `mise.toml` とタスクが動く場面では、ワークフローに渡すシークレットと権限を絞っておく。これは mise に限らず、CI で他人のコードを動かすときの一般的な注意である。

## GitHub の API の制限

`github:` や `aqua` のバックエンドはバージョンの一覧を GitHub の API から取得する。認証なしの API には回数の制限があり、CI では超えやすい。`mise-action` は、ツールのインストールのあいだ、ワークフローのトークンを mise に渡すので、ふつうは問題にならない。あとのステップで `mise install` や `mise use` を実行するなら、そのステップに `GITHUB_TOKEN` を渡す。

```yaml
      - run: mise install
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

ロックファイルがあれば、バージョンの一覧を取得しないので、API の呼び出しそのものが減る。

## ほかの CI

GitLab CI などでは最初にインストールスクリプトで mise を入れ、`mise install` と `mise run` を実行すればよい。公式の Docker イメージをジョブのイメージに使う方法もある。次の[「Docker イメージで使う」](docker.md)を参照してほしい。

手元と CI に加えて、mise を入れていない人にも同じ手順で動かしてもらいたいときは、`mise generate install-script --localize --write` で、決まったバージョンの mise を初回にダウンロードするラッパースクリプト（`bin/mise`）を作り、コミットしておく方法がある。
