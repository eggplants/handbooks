# 作業ディレクトリのファイル

Terraform を動かすと、作業ディレクトリに、設定ファイル以外のファイルが現れる。どれを自分で書き、どれを Terraform が作り、どれをバージョン管理に入れるのか。一覧にして、実際に作って確かめる。

## 一覧

自分で書くファイルの主なものは、次の四種類である。本書で扱わない `*.tfquery.hcl` や `*.tfmigrate.hcl` もある。

| ファイル | 中身 | バージョン管理 |
|---|---|---|
| `*.tf`、`*.tf.json` | 設定 | 入れる |
| `override.tf`、`*_override.tf` | 設定の上書き | 場合による |
| `terraform.tfvars`、`*.auto.tfvars` | 変数の値 | 場合による |
| `*.tftest.hcl`、`tests/` | テスト | 入れる |

`.tfvars` のファイルは機密情報を含まなければ入れる。上書きファイルはあとの「設定を上書きする」で見る。

Terraform が作るファイルは、次のとおりである。バージョン管理に入れるのは `.terraform.lock.hcl` だけで、ほかは入れない。

| ファイル | 作る操作 | 中身 |
|---|---|---|
| `.terraform.lock.hcl` | `init` | 選んだプロバイダーのバージョン |
| `.terraform/` | `init` | プロバイダー、モジュール、バックエンドの設定、選んだワークスペース |
| `terraform.tfstate` | `apply` | 状態 |
| `terraform.tfstate.backup` | `apply` | 一つ前の状態 |
| `terraform.tfstate.UNIX時刻.backup` | `state` のコマンド | 書き換える前の状態 |
| `terraform.tfstate.d/` | `workspace new` | ワークスペースごとの状態 |
| `.terraform.tfstate.lock.info` | 状態のロック | ロックの情報。操作が終われば消える（強制終了されると残る） |
| 計画ファイル | `plan -out` | 保存した計画。名前は `-out` に渡したもの |

状態ファイルと計画ファイルには、機密情報が平文で入りうる（[「機密情報の扱い」](../secrets/README.md)）。`.terraform/` にも、`-backend-config` で渡した値が入る。

## 実際に作る

小さな設定を作り、コマンドを順に実行して、ファイルが増えるようすを見る。設定はローカルのモジュールと、プロバイダーを一つ使う。

```console
$ mkdir -p files-demo/modules/pet files-demo/work
$ cd files-demo/work
```

```hcl
resource "random_pet" "this" {}

output "name" {
  value = random_pet.this.id
}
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

module "pet" {
  source = "../modules/pet"
}

resource "terraform_data" "app" {
  input = "v1"
}
```

`terraform init` が作るのは、`.terraform/` と `.terraform.lock.hcl` である。

```console
$ terraform init -no-color > /dev/null
$ ls -A
.terraform  .terraform.lock.hcl  main.tf
$ ls -A .terraform
modules  providers
```

`.terraform/` の中にはプロバイダーの実行ファイルと、使っているモジュールの一覧が入る。

```console
$ find .terraform/providers -type f
.terraform/providers/registry.terraform.io/hashicorp/random/3.9.1/linux_amd64/terraform-provider-random_v3.9.1_x5
.terraform/providers/registry.terraform.io/hashicorp/random/3.9.1/linux_amd64/LICENSE.txt
$ jq -c '.Modules[]' .terraform/modules/modules.json
{"Key":"","Source":"","Dir":"."}
{"Key":"pet","Source":"../modules/pet","Dir":"../modules/pet"}
```

`terraform apply` が、状態ファイルを作る。もう一度 `apply` して、状態が変わると、一つ前の状態が `.backup` として残る。

```console
$ terraform apply -auto-approve -no-color > /dev/null
$ ls -A
.terraform  .terraform.lock.hcl  main.tf  terraform.tfstate
$ sed -i 's/v1/v2/' main.tf
$ terraform apply -auto-approve -no-color > /dev/null
$ ls -A
.terraform           main.tf            terraform.tfstate.backup
.terraform.lock.hcl  terraform.tfstate
```

計画ファイルと、`terraform state` のコマンドが書き換える前の状態も、ファイルになる。

```console
$ terraform plan -out=tfplan -no-color > /dev/null
$ terraform state rm module.pet.random_pet.this
Removed module.pet.random_pet.this
Successfully removed 1 resource instance(s).
$ ls -A
.terraform           terraform.tfstate                    tfplan
.terraform.lock.hcl  terraform.tfstate.1796855333.backup
main.tf              terraform.tfstate.backup
```

`terraform.tfstate.` に続く数字は書き換えた時刻（UNIX 時刻）である。

ワークスペースを作ると、状態の置き場所が増えて、選んでいるワークスペースの名前が `.terraform/environment` に入る。

```console
$ terraform workspace new dev -no-color > /dev/null
$ find terraform.tfstate.d
terraform.tfstate.d
terraform.tfstate.d/dev
$ cat .terraform/environment
dev
```

## 設定を上書きする

名前が `override.tf` のファイルと、`_override.tf` で終わるファイルは、ほかのファイルの設定を上書きする。`.tf.json` の形でもよい。上書きファイルはほかのファイルを読んだあとに読み込まれる。

まず、通常のファイルで、同じリソースをもう一度書くと、重複のエラーになる。

```console
$ cd ../..
$ mkdir override-demo
$ cd override-demo
```

```hcl
variable "size" {
  type    = number
  default = 1
}

resource "terraform_data" "app" {
  input = "from main.tf, size ${var.size}"
}
```

```hcl
resource "terraform_data" "app" {
  input = "from extra.tf"
}
```

```console
$ terraform validate -no-color 2>&1 | grep '^Error'
Error: Duplicate resource "terraform_data" configuration
```

同じ内容を `override.tf` に書くと、エラーにならず、`input` が置き換わる。

```hcl
resource "terraform_data" "app" {
  input = "from override.tf"
}
```

```console
$ rm extra.tf
$ terraform plan -no-color | grep '+ input'
      + input  = "from override.tf"
```

`variable` の `default` のように、ブロックの一部だけを書いて、置き換えられる。上書きファイルが複数あると、ファイル名の辞書順に適用されて、後のファイルが勝つ。

```hcl
variable "size" {
  default = 7
}
```

```hcl
variable "size" {
  default = 5
}
```

```console
$ rm override.tf
$ terraform plan -no-color | grep '+ input'
      + input  = "from main.tf, size 5"
```

`size` は、`zz_override.tf` の `5` になった。上書きするブロックがほかのファイルになければ、エラーになる。

```hcl
resource "terraform_data" "nope" {
  input = "x"
}
```

```console
$ terraform validate -no-color 2>&1 | grep '^Error'
Error: Missing resource to override
```

上書きファイルは、元のファイルを読んだだけでは、実際の値が分からなくなる。使う場面は、限るのがよい。手元だけで値を差し替えるファイルなら、バージョン管理に入れない。チームで共有するなら、入れる。

なお、Terraform は、名前が `.` で始まるファイル、`~` で終わるファイル、`#` で囲まれたファイルを、読まない。エディターが作る、一時ファイルや退避ファイルを避けるためである。

```console
$ rm override.tf aa_override.tf zz_override.tf
$ printf 'variable "size" {\n  default = 9\n}\n' > override.tf~
$ printf 'variable "size" {\n  default = 9\n}\n' > .override.tf
$ terraform plan -no-color | grep '+ input'
      + input  = "from main.tf, size 1"
```

`size` は、`main.tf` の `1` のままである。

## バージョン管理に入れないものを除く

`.gitignore` に、Terraform が作るファイルのうち、入れないものを書く。

```text
.terraform/
*.tfstate
*.tfstate.*
tfplan
```

`*.tfstate.*` は、`terraform.tfstate.backup`、`terraform.tfstate.UNIX時刻.backup`、`terraform.tfstate.d/`、`.terraform.tfstate.lock.info` を、まとめて除く。`tfplan` は、計画ファイルに付けた名前である。`.gitignore` を置いて、Git が何を管理の対象にするかを見る。

```console
$ cd ../files-demo
$ git init -q
$ git status --short -uall
?? .gitignore
?? modules/pet/main.tf
?? work/.terraform.lock.hcl
?? work/main.tf
```

管理の対象になるのは、設定、モジュール、ロックファイル、`.gitignore` である。
