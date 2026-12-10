# `terraform init`: 作業ディレクトリを初期化する

`terraform init` は、設定を動かすために必要なものを、作業ディレクトリに用意するコマンドである。設定が使うプロバイダーを取得し、モジュールを取得し、状態の置き場所（バックエンド）を準備する。新しい作業ディレクトリで最初に実行する。ほかの人が作った設定を手元に取得したときも、`plan` の前に一度実行する。

## 空のディレクトリで実行する

設定のないディレクトリで実行すると、何も取得せずに終わる。

```console
$ cd empty
$ terraform init
Terraform initialized in an empty directory!

The directory has no Terraform configuration files. You may begin working
with Terraform immediately by creating Terraform configuration files.
```

`*.tf` ファイルがないだけで、エラーにはならない。次は設定を置いてから実行する。

## プロバイダーを取得する

この章の例の設定を、`hello` ディレクトリに書く。`required_providers` が、使うプロバイダーと、許すバージョンの範囲を宣言する。

```console
$ cd ..
$ mkdir hello
$ cd hello
```

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
    local = {
      source  = "hashicorp/local"
      version = "~> 2.9"
    }
  }
}

resource "random_pet" "name" {
  length = 2
}

resource "local_file" "greeting" {
  filename = "${path.module}/greeting.txt"
  content  = "Hello, ${random_pet.name.id}!\n"
}
```

`version = "~> 3.9"` は、3.9 以上で 4.0 未満という範囲を表す。`terraform init` を実行する。

```console
$ terraform init
Initializing the backend...

Initializing provider plugins...
- Finding hashicorp/local versions matching "~> 2.9"...
- Finding hashicorp/random versions matching "~> 3.9"...
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (signed by HashiCorp)
- Installing hashicorp/local v2.9.1...
- Installed hashicorp/local v2.9.1 (signed by HashiCorp)

Terraform has created a lock file .terraform.lock.hcl to record the provider
selections it made above. Include this file in your version control repository
so that Terraform can guarantee to make the same selections by default when
you run "terraform init" in the future.

Terraform has been successfully initialized!

You may now begin working with Terraform. Try running "terraform plan" to see
any changes that are required for your infrastructure. All Terraform commands
should now work.

If you ever set or change modules or backend configuration for Terraform,
rerun this command to reinitialize your working directory. If you forget, other
commands will detect it and remind you to do so if necessary.
```

「Finding ... versions matching」の行が、`required_providers` の `version` で絞り込んだ候補を探している段階である。見つけたバージョンを「Installing」で取得し、「Installed」で取り付けを終える。`signed by HashiCorp` は、HashiCorp 自身が署名したプロバイダーであることを、署名を検証して確かめた印である。プロバイダーが二つ以上あるとき、取得の順番は実行のたびに入れ替わることがある。

## 何が作られたか

`init` のあと、作業ディレクトリには二つのものが増えている。

```console
$ ls -A
.terraform  .terraform.lock.hcl  main.tf
$ du -sh .terraform
35M     .terraform
$ find .terraform -type f
.terraform/providers/registry.terraform.io/hashicorp/local/2.9.1/linux_amd64/terraform-provider-local_v2.9.1_x5
.terraform/providers/registry.terraform.io/hashicorp/local/2.9.1/linux_amd64/LICENSE.txt
.terraform/providers/registry.terraform.io/hashicorp/random/3.9.1/linux_amd64/terraform-provider-random_v3.9.1_x5
.terraform/providers/registry.terraform.io/hashicorp/random/3.9.1/linux_amd64/LICENSE.txt
```

`.terraform/` の中に、取得したプロバイダーの実行ファイルが入っている。この例の `random` と `local` はどちらも約 18 MB あり、プロバイダーは作業ディレクトリごとに複製される。複数の作業ディレクトリで同じプロバイダーを使うなら、取得を共有する方法がある（[「プラグインキャッシュで `terraform init` を速くする」](../recipes/plugin-cache.md)）。`.terraform/` はいつでも `init` で作り直せるので、バージョン管理には入れない。

もう一つの `.terraform.lock.hcl` は取得したプロバイダーのバージョンを記録するファイルである。

```console
$ cat .terraform.lock.hcl
# This file is maintained automatically by "terraform init".
# Manual edits may be lost in future updates.

provider "registry.terraform.io/hashicorp/local" {
  version     = "2.9.1"
  constraints = "~> 2.9"
  hashes = [
    "h1:qGLHCuYSus+uHNnoEL4SuJqOs5yrNOcB7gnuHoVqizo=",
    "zh:25606c7a5e308144fb627f6e31611bb52ff72bb9ae2d27af39673ab1a6b3c1bf",
...
  ]
}

provider "registry.terraform.io/hashicorp/random" {
  version     = "3.9.1"
  constraints = "~> 3.9"
  hashes = [
    "h1:g40qr7yDmIpaur4SsK5BcOda3HSo1RJ6zHVMqN4EJ+0=",
    "zh:05f4734c1f0be840b711b3eff259ebc5fca436784c728955b1678078466f48d7",
...
  ]
}
```

`version` に実際のバージョン、`constraints` に設定に書いた範囲、`hashes` に取得したファイルの検証用の値が入る。このファイルは**バージョン管理に入れる**。ほかの人や CI が `init` を実行したときに、同じバージョンが選ばれるようにするためである。仕組みは[「ロックファイルとアップグレード」](../providers/lock.md)で詳しく扱う。

バージョン管理から外すものを `.gitignore` に書くなら、次のとおりである。

```text
.terraform/
*.tfstate
*.tfstate.*
```

`*.tfstate` は、次のページ以降に出てくる状態ファイルである。

## 何度実行してもよい

`terraform init` は、何度実行してもよい。設定や状態を消さないことは、コマンドのヘルプにも書かれている。ロックファイルに記録があるバージョンを選び、`.terraform/` にすでに取得してあるものは、再取得せずに使う。ロックファイルだけが残っていて `.terraform/` がなければ、記録のバージョンを取得し直す。

```console
$ terraform init
Initializing the backend...

Initializing provider plugins...
- Reusing version 3.9.1 of hashicorp/random from the dependency lock file
- Reusing version 2.9.1 of hashicorp/local from the dependency lock file
- Using previously-installed hashicorp/local v2.9.1
- Using previously-installed hashicorp/random v3.9.1

Terraform has been successfully initialized!

You may now begin working with Terraform. Try running "terraform plan" to see
any changes that are required for your infrastructure. All Terraform commands
should now work.

If you ever set or change modules or backend configuration for Terraform,
rerun this command to reinitialize your working directory. If you forget, other
commands will detect it and remind you to do so if necessary.
```

「Reusing version」と「Using previously-installed」は、ロックファイルの記録と、すでに取得してあるものを使ったことを示す。

## 設定を変えたあとに実行し直す

プロバイダーやモジュールを増やしたり、バックエンドを変えたりしたら、`init` を実行し直す。実行し忘れると、次の `terraform plan` が教えてくれる。`time` プロバイダーのリソースを足してみる。

```hcl
resource "time_static" "start" {}
```

```console
$ terraform plan
╷
│ Error: Inconsistent dependency lock file
│
│ The following dependency selections recorded in the lock file are
│ inconsistent with the current configuration:
│   - provider registry.terraform.io/hashicorp/time: required by this configuration but no version is selected
│
│ To update the locked dependency selections to match a changed configuration,
│ run:
│   terraform init -upgrade
╵
```

メッセージは `terraform init -upgrade` を案内しているが、足りないのは新しく足したプロバイダーだけなので、`-upgrade` なしの `terraform init` で足りる。実行すると、足りなかったプロバイダーだけが取得される。

```console
$ terraform init
Initializing the backend...

Initializing provider plugins...
- Reusing version 3.9.1 of hashicorp/random from the dependency lock file
- Reusing version 2.9.1 of hashicorp/local from the dependency lock file
- Finding latest version of hashicorp/time...
- Using previously-installed hashicorp/local v2.9.1
- Installing hashicorp/time v0.14.2...
- Installed hashicorp/time v0.14.2 (signed by HashiCorp)
- Using previously-installed hashicorp/random v3.9.1

Terraform has made some changes to the provider dependency selections recorded
in the .terraform.lock.hcl file. Review those changes and commit them to your
version control system if they represent changes you intended to make.

Terraform has been successfully initialized!

You may now begin working with Terraform. Try running "terraform plan" to see
any changes that are required for your infrastructure. All Terraform commands
should now work.

If you ever set or change modules or backend configuration for Terraform,
rerun this command to reinitialize your working directory. If you forget, other
commands will detect it and remind you to do so if necessary.
```

「Terraform has made some changes to the provider dependency selections」の行は、ロックファイルに `time` の記録が足されたことを示す。更新されたロックファイルも、バージョン管理に入れる。

## 主なオプション

`init` が受け取るオプションのうち、よく使うものを挙げる。

| オプション | 働き |
|---|---|
| `-upgrade` | ロックファイルの記録にとらわれず、制約の範囲で最新のプロバイダーとモジュールを選び直す |
| `-backend=false` | バックエンドの初期化を飛ばす。`validate` だけを動かしたいときに使う |
| `-backend-config=...` | `backend` ブロックの設定を、ファイルやコマンドラインから補う |
| `-reconfigure` | 保存してあるバックエンドの設定を無視して、設定ファイルのとおりに初期化し直す |
| `-migrate-state` | バックエンドを変えたとき、既存の状態を新しい置き場所に移す |
| `-input=false` | 質問を出さない。質問が必要なら、エラーで止まる |
| `-lockfile=readonly` | ロックファイルを書き換えない。ロックに無いバージョンが必要なら、エラーで止まる |
| `-plugin-dir=DIR` | `DIR` にあるプロバイダーだけを使い、ネットワークからは取得しない |
| `-from-module=SOURCE` | 空のディレクトリに、モジュールの中身を複製してから初期化する |
| `-get=false` | モジュールを取得しない |
| `-json` | 進行状況を JSON で出す |

バックエンドに関するオプションは[「`backend`: 状態の置き場所を変える」](../state/backend.md)で、`-upgrade` と `-lockfile=readonly` は[「ロックファイルとアップグレード」](../providers/lock.md)で扱う。
