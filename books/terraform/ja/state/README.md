# 状態

Terraform は、設定ファイルを読むだけでは、何が作られているかを知らない。`resource "random_pet" "name"` と書いてあっても、それがすでに作られたのか、まだなのか、設定の中には書かれていない。その記録を持つのが、**状態**（state）である。状態は設定に書いたリソースと、実際に作られたものを結び付ける。

![設定ファイル、状態、実際のリソースの三角形。plan は、設定と状態を比べ、状態と実際のリソースの差も確かめて、計画を作る。apply は、実際のリソースを変えて、状態を更新する](../images/state-triangle.svg)

`terraform plan` は、三つのものを比べて、計画を作る。設定ファイル（あるべき姿）、状態（前回の `apply` の結果）、実際のリソース（いまの姿）である。状態はリソースの属性も記録しているので、`-refresh=false` を付ければ、実物への問い合わせを省いて、設定と状態の差だけで計画を立てられる。

## 状態はどこにあるか

既定では、状態は、作業ディレクトリの `terraform.tfstate` というファイルに、JSON で書かれる。これを、**ローカルの状態**と呼ぶ。`terraform apply` を実行するたびに更新される。

```console
$ mkdir state-demo
$ cd state-demo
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

```console
$ terraform apply -auto-approve -no-color | grep -E 'Creation complete|Apply complete'
random_pet.name: Creation complete after 0s [id=fond-calf]
local_file.greeting: Creation complete after 0s [id=ff3bb97d3db08ed0157e2443c3edae4fbb38aab4]
Apply complete! Resources: 2 added, 0 changed, 0 destroyed.
$ ls
greeting.txt  main.tf  terraform.tfstate
$ terraform state list
local_file.greeting
random_pet.name
```

状態の中身は `terraform show` で読みやすく表示できる。

```console
$ terraform show -no-color
# local_file.greeting:
resource "local_file" "greeting" {
    content              = <<-EOT
        Hello, fond-calf!
    EOT
    content_base64sha256 = "DI37s+d3Ng6nse24kjkseB76Odopx7mo0dxvofdRxjc="
    content_base64sha512 = "0O60wabdif6YGjPVqijxBxdxumr59XLW1xtN6+geoRcvqq/2Vmztxd+ogVs7h/lGrYHRIu6QjoQg2EHZVJO4sA=="
    content_md5          = "09c3091d60e3c5aca7628e20572cad5d"
    content_sha1         = "ff3bb97d3db08ed0157e2443c3edae4fbb38aab4"
    content_sha256       = "0c8dfbb3e777360ea7b1edb892392c781efa39da29c7b9a8d1dc6fa1f751c637"
    content_sha512       = "d0eeb4c1a6dd89fe981a33d5aa28f1071771ba6af9f572d6d71b4debe81ea1172faaaff6566cedc5dfa8815b3b87f946ad81d122ee908e8420d841d95493b8b0"
    directory_permission = "0777"
    file_permission      = "0777"
    filename             = "./greeting.txt"
    id                   = "ff3bb97d3db08ed0157e2443c3edae4fbb38aab4"
}

# random_pet.name:
resource "random_pet" "name" {
    id        = "fond-calf"
    length    = 2
    separator = "-"
}
```

`random_pet.name` の `id` が、`local_file.greeting` の `content` に入っているのが分かる。状態には、リソースの属性がそのまま記録されている。

## 状態を失うと

状態は Terraform の記憶である。失うと、Terraform は、すでにリソースがあることを忘れる。状態ファイルを消して、`plan` を実行してみる。

```console
$ rm terraform.tfstate terraform.tfstate.backup
rm: cannot remove 'terraform.tfstate.backup': No such file or directory
$ terraform plan -no-color | grep -E '^  # |^Plan:'
  # local_file.greeting will be created
  # random_pet.name will be created
Plan: 2 to add, 0 to change, 0 to destroy.
```

実際には、ファイルも作られているのに、計画は、二つとも新しく作ると言っている。`apply` すると、`random_pet` は別の名前で新しく作られ、`local_file` は同じパスのファイルを上書きする。リソースが実在するのに、状態を失った場合は、`terraform import` で、状態に取り込み直す（[「`import`: 既存のものを取り込む」](../refactor/import.md)）。

## 状態の扱いの決まり

状態は設定と同じくらい大切な、運用上の資産である。次の決まりを守る。

- 状態ファイルを、手で書き換えない。名前の変更や取り込みには、`terraform state` のコマンドや、`moved`、`import` ブロックを使う。
- 状態ファイルには、機密情報が平文で含まれうる。バージョン管理に入れない。アクセスを制限する（[「機密情報の扱い」](../secrets/README.md)）。
- 複数人や CI で同じ設定を扱うときは、状態を、全員が使える共有の場所に置き、同時実行を防ぐロックを使う（[「`backend`: 状態の置き場所を変える」](backend.md)、[「ロックと `terraform force-unlock`」](locking.md)）。
