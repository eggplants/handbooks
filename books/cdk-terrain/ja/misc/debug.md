# `cdktn debug`: 環境の情報を出す

`cdktn` の動作がおかしいとき、不具合の報告に添える情報を、`cdktn debug` で集められる。`cdktn` のバージョン、Node.js、プロバイダーの組み合わせが、まとめて出る。

```console
$ cd ~/providers-demo
$ cdktn debug
cdktn debug
language: typescript
cdktn-cli: 0.25.1
node: v24.22.2
cdktn: 0.25.1
cdktf: null
constructs: 10.8.1
jsii: null
terraform: 1.13.10
arch: x64
os: linux 7.3.0-11-generic
providers
archive@~> 2.8 (LOCAL)
        terraform provider version: 2.8.1
time@~>0.12 (LOCAL)
        terraform provider version: 0.14.2
@cdktn/provider-local (PREBUILT)
        terraform provider version: 2.9.1
        prebuilt provider version: 15.0.0
        cdktf version: undefined
        cdktn version: ^0.25.0
@cdktn/provider-null (PREBUILT)
        terraform provider version: 3.3.2
        prebuilt provider version: 16.0.0
        cdktf version: undefined
        cdktn version: ^0.25.0
@cdktn/provider-random (PREBUILT)
        terraform provider version: 3.9.1
        prebuilt provider version: 16.0.0
        cdktf version: undefined
        cdktn version: ^0.25.0
```

| 項目 | 内容 |
|---|---|
| `language` | `cdktf.json` の `language` |
| `cdktn-cli`、`node` | 動かしている CLI と Node.js のバージョン |
| `cdktn`、`cdktf`、`constructs`、`jsii` | プロジェクトにインストールされているライブラリのバージョン。入っていなければ `null` |
| `terraform` | 呼び出す Terraform か OpenTofu のバージョン。OpenTofu でも、ラベルは `terraform` |
| `arch`、`os` | CPU と OS |
| `providers` | 入っているプロバイダーと、ビルド済みか（`PREBUILT`）、ローカルに生成したかの区別 |

`--json` を付けると、同じ内容を JSON で出す。

```console
$ cdktn debug --json | jq -c 'del(.providers)'
{"language":"typescript","cdktn-cli":"0.25.1","node":"v24.22.2","cdktn":"0.25.1","cdktf":null,"constructs":"10.8.1","jsii":null,"terraform":"1.13.10","arch":"x64","os":"linux 7.3.0-11-generic"}
```

プロジェクトのディレクトリの外で実行すると、`language` が `null` になる。`cdktn debug` は、エラーが起きたときにも、末尾に `Collecting Debug Information...` として同じ情報を出す。
