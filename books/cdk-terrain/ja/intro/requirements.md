# 動作環境

`cdktn` は Node.js で動き、Terraform か OpenTofu のどちらかを呼び出す。このほかに、アプリケーションを書く言語の処理系が要る。

## Node.js

CLI である `cdktn-cli` は Node.js 22.23.4 以上を要求する（`package.json` の `engines`）。`cdktn init` が作る TypeScript のプロジェクトも、`engines` に `node >=22.0` を書く。Python など TypeScript 以外の言語で書くときも、`cdktn` コマンドが Node.js の上で動くので、Node.js は必要になる。

```console
$ node --version
v24.22.2
```

## Terraform か OpenTofu

実際にインフラを変えるのは、`cdktn` が呼び出す Terraform か OpenTofu である。どちらか一つを PATH に置く。

```console
$ tofu version
OpenTofu v1.13.10
on linux_amd64
$ terraform version
Terraform v1.17.2
on linux_amd64
```

`cdktn` は、バージョンが 1.2.0 より古い Terraform を見つけると警告する。`cdktn init` が作る `cdktf.json` の `targetVersions` には、既定で Terraform 1.5.7 以降と OpenTofu 1.6.0 以降が書かれる。`cdktn` の開発では Terraform 1.5.7 と 1.16.1、OpenTofu 1.12.6 でテストしている。本書の実行例は OpenTofu 1.13.10 で動かした。

どちらを使うかの決まり方は[「OpenTofu と Terraform を切り替える」](../recipes/engines.md)で説明する。

`cdktn synth` は Terraform も OpenTofu も呼び出さないので、どちらも入っていない環境で実行できる。`cdktn diff` と `cdktn deploy` は、PATH に `tofu`（または `terraform`）が見つからないと、`spawn tofu ENOENT` というエラーのスタックトレースを出して止まる。

## 言語の処理系

アプリケーションを書く言語の処理系も要る。本書では TypeScript と Python の例を載せる。

| 言語 | 必要なもの |
|---|---|
| TypeScript | Node.js と npm。`cdktn init` がテンプレートの依存を `npm install` する |
| Python | Python 3.10 以上と pip（`cdktn` パッケージの `requires_python`） |

Java、C#、Go のテンプレートもあるが、本書では動かしていない。

## OS

`cdktn` のリポジトリの CI は Linux で動いている。Windows の統合テストはいまのところ無効になっていて、macOS の CI は見当たらない。本書の実行例は Linux（x64）で動かした。

## ネットワーク

手順のいくつかはインターネットへのアクセスを必要とする。

- `cdktn init` と `cdktn provider add` は npm（または PyPI）から依存を取得する。
- `tofu init`（`cdktn diff` と `cdktn deploy` が内部で実行する）は、プロバイダーをレジストリから取得する。
- `cdktn get` は、プロバイダーとモジュールのスキーマをレジストリから取得する。
