# 環境変数

Terraform は環境変数でも挙動を変えられる。CI のように、コマンドラインや設定ファイルを書き換えにくい場面で役に立つ。`terraform` コマンドが読む主な環境変数を、働きごとに整理した。動かして確かめたものには出力を添えた。

## 入力と実行の仕方

| 変数 | 働き |
|---|---|
| `TF_VAR_名前` | 入力変数の値を渡す（[「変数の値の渡し方と優先順位」](../values/passing.md)） |
| `TF_INPUT` | `false` か `0` で、`-input=false` と同じになる |
| `TF_IN_AUTOMATION` | 空でない値で、人が画面を見ていることを前提にした案内を出さなくする |
| `TF_CLI_ARGS` | すべてのサブコマンドに、オプションを足す |
| `TF_CLI_ARGS_サブコマンド名` | 指定したサブコマンドだけに、オプションを足す（`TF_CLI_ARGS_plan` など） |
| `TF_WORKSPACE` | 使うワークスペースを決める |

次の例は変数 `env` を一つ持つ設定を使う。

```console
$ mkdir env-demo
$ cd env-demo
```

```hcl
variable "env" {
  type = string
}

resource "terraform_data" "app" {
  input = "${var.env}: ${terraform.workspace}"
}

output "app" {
  value = terraform_data.app.output
}
```

### `TF_INPUT`

値の決まっていない変数があると、`terraform plan` は入力を求める。`TF_INPUT` に `0` か `false` を入れると、入力を求めずに、エラーで終わる。CI で、入力待ちのまま止まるのを防げる。

```console
$ TF_INPUT=0 terraform plan -no-color 2>&1 | grep '^Error'
Error: No value for required variable
```

### `TF_IN_AUTOMATION`

空でない値を入れると、人がコマンドプロンプトで実行していることを前提にした案内が、出なくなる。たとえば `terraform plan` は `-out` を使わなかったときに、注意の文を出す。

```console
$ terraform plan -no-color -var env=ci | sed -n '/^Note:/,$p'
Note: You didn't use the -out option to save this plan, so Terraform can't
guarantee to take exactly these actions if you run "terraform apply" now.
$ TF_IN_AUTOMATION=1 terraform plan -no-color -var env=ci | sed -n '/^Note:/,$p'
```

二つ目では、`Note:` が出なかった。`terraform init` が最後に出す、次の操作の案内も同じように出なくなる。

### `TF_CLI_ARGS`

`TF_CLI_ARGS_plan` に書いたオプションは `terraform plan` のコマンドラインに足される。値はシェルのように、空白で区切られる。

```console
$ TF_CLI_ARGS_plan='-var env=ci' terraform plan -no-color | grep '+ input'
      + input  = "ci: default"
```

コマンドラインにも同じオプションを書くと、そちらが優先される。環境変数のオプションはコマンドラインの引数より前に置かれるためである。

```console
$ TF_CLI_ARGS_plan='-var env=ci' terraform plan -no-color -var env=dev | grep '+ input'
      + input  = "dev: default"
```

名前にサブコマンドを付けない `TF_CLI_ARGS` はすべてのサブコマンドに足される。そのサブコマンドが受け付けないオプションが入っていると、失敗する。エラーの文言はサブコマンドで違い、`version` や `output` なら `Failed to parse command-line flags`、`fmt` なら `flag provided but not defined` と出る。オプションを足したいサブコマンドが決まっているなら、`TF_CLI_ARGS_サブコマンド名` を使う。

### `TF_WORKSPACE`

`TF_WORKSPACE` は、`terraform workspace select` で選んだワークスペースに代わって、使うワークスペースを決める。ワークスペースを作っていなくても、エラーにならない。

```console
$ terraform apply -auto-approve -var env=a -no-color | grep -E '^app|Apply complete'
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
app = "a: default"
$ TF_WORKSPACE=staging terraform apply -auto-approve -var env=a -no-color | grep -E '^app|Apply complete'
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
app = "a: staging"
$ terraform workspace list
* default
  staging
```

`staging` を作っていなかったのに、二つ目の `apply` は空の状態に、リソースをすべて作った。ワークスペースも作られた。名前を打ち間違えても同じことが起きるので、気づかないうちに、別の状態へ反映してしまう。`TF_WORKSPACE` が設定されていると、`workspace select` はエラーで断られる。`workspace new` も、`TF_WORKSPACE` と違う名前を作ろうとすると断られる。

## `TF_DATA_DIR`: `.terraform` の置き場所

`TF_DATA_DIR` は、`.terraform` ディレクトリの場所を変える。

```console
$ cd ..
$ mkdir data-dir
$ cd data-dir
```

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
  }
}

resource "random_pet" "x" {}
```

```console
$ TF_DATA_DIR=/home/alice/data terraform init -no-color | grep Installed
- Installed hashicorp/random v3.9.1 (signed by HashiCorp)
$ ls -A
.terraform.lock.hcl  main.tf
$ ls /home/alice/data
providers
```

作業ディレクトリには、`.terraform` ができず、ロックファイル `.terraform.lock.hcl` だけが残った。プロバイダーは `TF_DATA_DIR` の中に入った。以後の `plan` や `apply` にも同じ値を渡す必要がある。渡さないと、`.terraform` の中を探して、プロバイダーが見つからない。

```console
$ terraform plan -no-color 2>&1 | grep '^Error'
Error: Required plugins are not installed
```

## ログ

| 変数 | 働き |
|---|---|
| `TF_LOG` | ログのレベル。`TRACE`、`DEBUG`、`INFO`、`WARN`、`ERROR`、`OFF`。`JSON` は、`TRACE` のログを JSON で出す。`TF_LOG_CORE` と `TF_LOG_PROVIDER` も設定しなければ、ログは出ない |
| `TF_LOG_PATH` | ログを書くファイル。ファイルがあれば、追記する。設定すると、ログは標準エラー出力に出なくなる |
| `TF_LOG_CORE` | Terraform 本体のログのレベル。`TF_LOG` が空のときに使われる |
| `TF_LOG_PROVIDER` | プロバイダーのログのレベル。`TF_LOG` と別に決められる |

ログを、ファイルに書いて、先頭の数行を見る。

```console
$ TF_LOG=info TF_LOG_PATH=/home/alice/terraform.log terraform version
Terraform v1.17.3
on linux_amd64
+ provider registry.terraform.io/hashicorp/random v3.9.1
$ head -n 3 /home/alice/terraform.log | cut -d' ' -f2-
[INFO]  Terraform version: 1.17.3
[INFO]  Go runtime version: go1.26.11
[INFO]  CLI args: []string{"terraform", "version"}
```

レベルの綴りを間違えると、警告を出して、いちばん細かい `TRACE` で動く。

```console
$ TF_LOG=loud terraform version 2>&1 | grep -o 'Invalid log level.*ERROR OFF]'
Invalid log level: "LOUD". Defaulting to level: TRACE. Valid levels are: [TRACE DEBUG INFO WARN ERROR OFF]
```

ログには、実行したコマンドの引数が残る。`-var` で渡した値はそのまま載る。環境変数 `TF_VAR_名前` で渡した値は載らない。

```console
$ TF_LOG=info terraform plan -no-color -var env=s3cret 2>&1 | grep 'CLI args' | cut -d' ' -f2-
[INFO]  CLI args: []string{"terraform", "plan", "-no-color", "-var", "env=s3cret"}
$ TF_VAR_env=s3cret TF_LOG=info terraform plan -no-color 2>&1 | grep 'CLI args' | cut -d' ' -f2-
[INFO]  CLI args: []string{"terraform", "plan", "-no-color"}
```

機密情報がどこに残るかは、[「機密情報の扱い」](../secrets/README.md)にまとめた。

## そのほかの変数

| 変数 | 働き |
|---|---|
| `TF_CLI_CONFIG_FILE` | CLI 設定ファイルの場所（[「CLI 設定ファイル」](cli-config.md)） |
| `TF_PLUGIN_CACHE_DIR` | プラグインキャッシュのディレクトリ（[「プラグインキャッシュで `terraform init` を速くする」](../recipes/plugin-cache.md)） |
| `TF_PLUGIN_CACHE_MAY_BREAK_DEPENDENCY_LOCK_FILE` | 空でも `0` でもない値で、ロックファイルに記録のないプロバイダーに、キャッシュのパッケージをそのまま使う。`false` でも有効になる（同上） |
| `TF_TOKEN_ホスト名` | レジストリのトークン。ホスト名の `.` を `_` に、`-` を `__` に置き換える（[「CLI 設定ファイル」](cli-config.md)） |
| `CHECKPOINT_DISABLE` | 空でない値で、バージョン確認の問い合わせを止める（[「動作環境」](../intro/requirements.md)） |
| `TF_REGISTRY_CLIENT_TIMEOUT` | レジストリへの問い合わせの待ち時間（秒）。既定は 10 |
| `TF_REGISTRY_DISCOVERY_RETRY` | レジストリへの問い合わせを、やり直す回数。既定は 1 |
| `TF_APPEND_USER_AGENT` | Terraform が使う User-Agent の末尾に、この文字列を足す |
| `TF_STATE_PERSIST_INTERVAL` | `apply` の途中で、状態をバックエンドに保存する間隔（秒）。既定は 20。20 より大きい値だけが使われる |
| `TF_REATTACH_PROVIDERS` | 起動済みのプロバイダーのプロセスに接続する。プロバイダーの開発者向けで、`init` はこのプロバイダーをインストールしない |

HCP Terraform に関わる変数（`TF_CLOUD_ORGANIZATION` など）は、本書では扱わない。

## バックエンドとプロバイダーの変数

バックエンドとプロバイダーには、それぞれが読む環境変数がある。たとえば、`pg` バックエンドは接続先の文字列 `conn_str` を、`PG_CONN_STR` から読める。環境変数で渡すと、値が、設定ファイルにも、コマンドラインにも、`.terraform/` にも残らない（[「機密情報の扱い」](../secrets/README.md)）。環境変数の名前はバックエンドやプロバイダーのドキュメントの、引数の説明に書かれている。
