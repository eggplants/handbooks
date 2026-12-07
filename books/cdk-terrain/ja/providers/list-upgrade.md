# `cdktn provider list` / `cdktn provider upgrade`

プロジェクトにどのプロバイダーが入っているかは、`package.json` と `cdktf.json` の両方を見ないと分からない。ビルド済みのパッケージは `package.json` の依存に、ローカルに生成したプロバイダーは `cdktf.json` の `terraformProviders` に書かれているからである。`cdktn provider list` は、この二つをまとめて表にする。

## `cdktn provider list`: 入っているプロバイダーを調べる

```console
$ cd ~/providers-demo
$ cdktn provider list
┌───────────────┬──────────────────┬───────┬─────────┬────────────┬────────────────────────┬─────────────────┐
│ Provider Name │ Provider Version │ CDKTF │ CDKTN   │ Constraint │ Package Name           │ Package Version │
├───────────────┼──────────────────┼───────┼─────────┼────────────┼────────────────────────┼─────────────────┤
│ time          │ 0.9.1            │       │         │ 0.9.1      │                        │                 │
├───────────────┼──────────────────┼───────┼─────────┼────────────┼────────────────────────┼─────────────────┤
│ archive       │ 2.8.1            │       │         │ ~> 2.8     │                        │                 │
├───────────────┼──────────────────┼───────┼─────────┼────────────┼────────────────────────┼─────────────────┤
│ local         │ 2.9.1            │       │ ^0.25.0 │            │ @cdktn/provider-local  │ 15.0.0          │
├───────────────┼──────────────────┼───────┼─────────┼────────────┼────────────────────────┼─────────────────┤
│ null          │ 3.3.2            │       │ ^0.25.0 │            │ @cdktn/provider-null   │ 16.0.0          │
├───────────────┼──────────────────┼───────┼─────────┼────────────┼────────────────────────┼─────────────────┤
│ random        │ 3.9.1            │       │ ^0.25.0 │            │ @cdktn/provider-random │ 16.0.0          │
└───────────────┴──────────────────┴───────┴─────────┴────────────┴────────────────────────┴─────────────────┘
```

列の意味は次のとおりである。

| 列 | 内容 |
|---|---|
| `Provider Name` | プロバイダーの名前 |
| `Provider Version` | プロバイダー本体のバージョン |
| `CDKTF`、`CDKTN` | ビルド済みのパッケージが、ピア依存として要求している `cdktf` と `cdktn` のバージョンの範囲 |
| `Constraint` | `cdktf.json` に書かれた、ローカルのプロバイダーのバージョン制約 |
| `Package Name`、`Package Version` | ビルド済みのパッケージの名前とバージョン |

ビルド済みのパッケージの行には `Package Name` と `CDKTN` が入り、ローカルに生成したプロバイダーの行には `Constraint` が入る。

`--json` を付けると、スクリプトで読める JSON で出力する。`local` がローカルに生成したプロバイダー、`prebuilt` がビルド済みのパッケージである。

```console
$ cdktn provider list --json | jq -c '.prebuilt[] | {providerName, providerVersion, packageVersion}'
{"providerName":"local","providerVersion":"2.9.1","packageVersion":"15.0.0"}
{"providerName":"null","providerVersion":"3.3.2","packageVersion":"16.0.0"}
{"providerName":"random","providerVersion":"3.9.1","packageVersion":"16.0.0"}
```

## `cdktn provider upgrade`: プロバイダーを新しくする

プロバイダーを新しいバージョンに上げるには、`cdktn provider upgrade` に名前を渡す。上げ方は入れ方で違う。

ビルド済みのパッケージなら、条件に合う最新のパッケージを入れ直す。すでに最新なら、そう表示して何もしない。

```console
$ cdktn provider upgrade random
Upgrading random...
[2026-12-07T07:17:06.721] [INFO] default - Checking if random is installed...
The latest version of @cdktn/provider-random is already installed: 16.0.0
```

ローカルに生成したプロバイダーなら、`cdktf.json` の制約を外して、最新のバージョンでバインディングを生成し直す。

```console
$ cdktn provider upgrade time
Upgrading time...
[2026-12-07T07:17:08.971] [INFO] default - Checking if time is installed...
1 local provider has been updated. Running cdktn get to update...
$ jq .terraformProviders cdktf.json
[
  "hashicorp/archive@~> 2.8",
  "hashicorp/time"
]
```

`time` の項目からバージョンの制約が消えた。制約を付けたままにしたいときは、上げ先の制約を指定する。

```console
$ cdktn provider upgrade "time@~>0.12"
Upgrading time...
[2026-12-07T07:17:12.477] [INFO] default - Checking if time is installed...
1 local provider has been updated. Running cdktn get to update...
$ jq .terraformProviders cdktf.json
[
  "hashicorp/archive@~> 2.8",
  "hashicorp/time@~>0.12"
]
```

入っていないプロバイダーを指定すると、`cdktn provider add` を使うように促すエラーになる。

```console
$ cdktn provider upgrade aws
Upgrading aws...
[2026-12-07T07:17:15.535] [INFO] default - Checking if aws is installed...
Usage Error: Trying to upgrade aws but it is not installed, please use "cdktn provider add aws" to add it.
```
