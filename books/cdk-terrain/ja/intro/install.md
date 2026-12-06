# `cdktn` の導入

`cdktn` コマンドは `cdktn-cli` という npm パッケージで配られている。Node.js が入っていれば、npm で入れられる。

## `npm`

グローバルに入れる。

```console
$ npm install --global cdktn-cli@0.25.1

added 249 packages in 7s
```

バージョンを付けずに `cdktn-cli` と書くと、そのときの最新のバージョンが入る。本書と同じ 0.25.1 で試すなら、上のようにバージョンを付ける。

## Homebrew

Homebrew の tap から入れる方法もある。

```console
$ brew install open-constructs/tap/cdktn
```

本書では Homebrew で入れる手順を動かしていない。tap の formula は本書を書いた時点（2026 年 12 月）で `cdktn-cli` の 0.22.1 と Node.js 20 を指していた。0.25.1 が要求する Node.js 22.23.4 以上とは合わないので、Homebrew で入れた場合は `cdktn --version` でバージョンを確かめてほしい。

## 入ったことを確かめる

`--version` でバージョンを確かめ、`--help` でコマンドの一覧を見る。

```console
$ cdktn --version
0.25.1
$ cdktn --help
cdktn

Commands:
  cdktn init                Create a new cdktn project from a template.
  cdktn get                 Generate CDK Constructs for Terraform providers and modules.
  cdktn convert             Converts a single file of HCL configuration to CDK Terrain. Takes the
                            file to be converted on stdin.
  cdktn deploy [stacks...]  Deploy the given stacks                                 [aliases: apply]
  cdktn destroy [stacks..]  Destroy the given stacks
  cdktn diff [stack]        Perform a diff (terraform plan) for the given stack      [aliases: plan]
  cdktn list                List stacks in app.
  cdktn login               Retrieves an API token to connect to Terraform Cloud or Terraform
                            Enterprise.
  cdktn synth               Synthesizes Terraform code for the given app in a directory.
                                                                               [aliases: synthesize]
  cdktn watch [stacks..]    [experimental] Watch for file changes and automatically trigger a deploy
  cdktn output [stacks..]   Prints the output of stacks                           [aliases: outputs]
```

`cdktn completion` は、シェルの補完スクリプトを出力する。出力をシェルの設定ファイルに追記すると、`cdktn diff` などのスタック名も補完される。

```console
$ cdktn completion
###-begin-cdktn-completions-###
#
# yargs command completion script
#
# Installation: /home/alice/.npm-global/bin/cdktn completion >> ~/.bashrc
```

出力の冒頭のコメントに、追記先の例が書かれている。bash なら `~/.bashrc` に、zsh なら `~/.zshrc` に追記する。

```console
$ cdktn completion >> ~/.bashrc
```

## プロジェクトの `cdktn` ライブラリ

`cdktn init` は、実行した `cdktn-cli` と同じバージョンの `cdktn` を、プロジェクトの `package.json` に書く（0.25.1 なら `"cdktn": "^0.25.1"`）。ライブラリのバージョンを上げるときは、プロジェクトで `npm run upgrade` を実行する。このスクリプトは `cdktn` と `cdktn-cli` をプロジェクトの `node_modules` の中で最新にするだけなので、PATH 上の `cdktn` コマンドはグローバルのバージョンのままである。上げるなら、グローバルの `cdktn-cli` も合わせて入れ直す。
