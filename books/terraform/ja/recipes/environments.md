# 環境ごとに値を切り替える

開発、検証、本番のように、同じ構成を、値を変えて、何度も使いたいことがある。値の違いだけなら、設定を一つにして、環境ごとの値を外に出せばよい。ただし、環境ごとの状態は別の場所に置く。状態を共有すると、開発の `apply` が、本番のリソースを変えてしまう。

環境の分け方には三つある。

| 分け方 | 設定 | 状態 | 向いている場面 |
|---|---|---|---|
| 変数ファイルとバックエンドの設定を切り替える | 一つ | 環境ごとに別 | 構成が同じで、値だけが違う |
| 環境ごとにディレクトリを作る | 環境ごとに別（共通部分は、モジュールにする） | 環境ごとに別 | 環境ごとに、構成や権限を変えたい |
| ワークスペースを使う | 一つ | 同じバックエンドの中で別 | 短命なコピーを作る |

三つ目の使いどころは[「`workspace`: 同じ設定で状態を分ける」](../state/workspace.md)で見た。ここでは、一つ目と二つ目を試す。

## 変数ファイルとバックエンドの設定を切り替える

設定は一つで、環境の違いは 2 種類のファイルに書く。

- `envs/環境名.tfvars`: 変数の値
- `envs/環境名.backend.hcl`: バックエンドの設定

バックエンドの設定は `terraform` ブロックに、種類だけを書いて、中身を空にしておく（部分設定）。中身は `terraform init` のときに、`-backend-config` で渡す。

```console
$ mkdir env-demo
$ cd env-demo
$ mkdir envs
```

```hcl
terraform {
  backend "local" {}
}

variable "env" {
  type = string
}

variable "size" {
  type = number
}

resource "terraform_data" "app" {
  input = "${var.env}: size ${var.size}"
}

output "app" {
  value = terraform_data.app.output
}
```

```hcl
env  = "dev"
size = 1
```

```hcl
path = "state/dev.tfstate"
```

```hcl
env  = "prod"
size = 3
```

```hcl
path = "state/prod.tfstate"
```

まず、開発の環境を作る。

```console
$ terraform init -backend-config=envs/dev.backend.hcl -no-color | grep -A1 'Successfully configured'
Successfully configured the backend "local"! Terraform will automatically
use this backend unless the backend configuration changes.
$ terraform apply -var-file=envs/dev.tfvars -auto-approve -no-color | grep -E 'Apply complete|^app ='
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
app = "dev: size 1"
```

次に、本番の環境へ切り替える。ここで、`init` をやり直すのを忘れて、本番の変数ファイルだけを渡すと、どうなるか。

```console
$ terraform plan -var-file=envs/prod.tfvars -no-color | sed -n '/Terraform will perform/,/^Plan:/p'
Terraform will perform the following actions:

  # terraform_data.app will be updated in-place
  ~ resource "terraform_data" "app" {
        id     = "b4e6f8c6-f4ea-b352-c1b4-ca569b2bb5ba"
      ~ input  = "dev: size 1" -> "prod: size 3"
      ~ output = "dev: size 1" -> (known after apply)
    }

Plan: 0 to add, 1 to change, 0 to destroy.
```

バックエンドは開発のままである。計画は開発の状態にあるリソースを、本番の値に書き換えるものになった。反映していたら、開発の環境が本番の値で、上書きされていた。

正しく切り替えるには、バックエンドの設定を、本番のものにして、`init` をやり直す。`-reconfigure` は、保存されているバックエンドの設定を無視して、バックエンドを初期化し直す。

```console
$ terraform init -reconfigure -backend-config=envs/prod.backend.hcl -no-color | grep -A1 'Successfully configured'
Successfully configured the backend "local"! Terraform will automatically
use this backend unless the backend configuration changes.
$ terraform apply -var-file=envs/prod.tfvars -auto-approve -no-color | grep -E 'Apply complete|^app ='
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
app = "prod: size 3"
```

状態は環境ごとに別のファイルに入った。

```console
$ ls state
dev.tfstate  prod.tfstate
```

### 取り違えを防ぐ

このやり方の弱点はバックエンドと変数ファイルの組み合わせを、人が選ぶことである。上で見たように、組み合わせを間違えても、Terraform は止めてくれない。

二つを一度に選ぶ、小さなスクリプトを用意すると、取り違えが起きにくい。

```sh
#!/bin/sh
# 使い方: sh tf.sh 環境名 plan|apply|destroy [オプション]
set -eu

env=$1
cmd=$2
shift 2

terraform init -reconfigure -input=false -no-color \
  -backend-config="envs/${env}.backend.hcl" > /dev/null
exec terraform "$cmd" -var-file="envs/${env}.tfvars" "$@"
```

```console
$ sh tf.sh dev plan -no-color | grep -E 'No changes|Plan:'
No changes. Your infrastructure matches the configuration.
$ sh tf.sh prod plan -no-color | grep -E 'No changes|Plan:'
No changes. Your infrastructure matches the configuration.
```

環境名を 1 回書くだけで、バックエンドと変数ファイルが、同じ環境のものになる。

## 環境ごとにディレクトリを作る

環境ごとに、構成や権限を変えたいなら、ディレクトリを分ける。共通の部分はモジュールにする。

```console
$ cd ..
$ mkdir dirs-demo
$ cd dirs-demo
$ mkdir -p modules/app envs/dev envs/prod
```

```hcl
variable "size" {
  type = number
}

resource "terraform_data" "app" {
  input = "size ${var.size}"
}

output "app" {
  value = terraform_data.app.output
}
```

```hcl
terraform {
  backend "local" {
    path = "dev.tfstate"
  }
}

module "app" {
  source = "../../modules/app"
  size   = 1
}

output "app" {
  value = module.app.app
}
```

```hcl
terraform {
  backend "local" {
    path = "prod.tfstate"
  }
}

module "app" {
  source = "../../modules/app"
  size   = 3
}

output "app" {
  value = module.app.app
}
```

```console
$ find . -type f | sort
./envs/dev/main.tf
./envs/prod/main.tf
./modules/app/main.tf
```

環境のディレクトリに入って、実行する。

```console
$ cd envs/dev
$ terraform init -no-color | grep -E 'Initializing modules|Terraform has been'
Initializing modules...
Terraform has been successfully initialized!
$ terraform apply -auto-approve -no-color | grep -E 'Apply complete|^app ='
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
app = "size 1"
```

`envs/prod` でも、同じ手順になる。

```console
$ cd ../prod
$ terraform init -no-color | grep -E 'Initializing modules|Terraform has been'
Initializing modules...
Terraform has been successfully initialized!
$ terraform apply -auto-approve -no-color | grep -E 'Apply complete|^app ='
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
app = "size 3"
```

ディレクトリを分けると、環境ごとに、`.terraform/`、ロックファイル、状態が別になる。バックエンドの認証情報も環境ごとに、別のものを使える。本番のディレクトリに入らなければ、本番は変わらない。代わりに、`terraform` ブロックやプロバイダーの設定が、環境の数だけ、重複する。

どの分け方でも、環境ごとに分けたいのは、値と状態に加えて、バックエンドの認証情報である。開発の担当者が本番の状態に書き込める認証情報を、持たないようにしておくと、取り違えが起きても、本番は変わらない。
