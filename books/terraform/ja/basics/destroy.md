# `terraform destroy`: 作ったものを片づける

`terraform destroy` は、この設定が管理しているものを、すべて削除する。実験で作ったものを片づけるときや、環境ごと不要になったときに使う。`terraform destroy` は、`terraform apply -destroy` の別名で、計画の表示、承認、反映の流れは `apply` と同じである。

## すべて削除する

前のページまでと同じ設定を、反映したところから始める。

```console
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

```console
$ terraform destroy
random_pet.name: Refreshing state... [id=evident-gibbon]
local_file.greeting: Refreshing state... [id=4df785c26d5843117a115895e31894e9644a3294]

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  - destroy

Terraform will perform the following actions:

  # local_file.greeting will be destroyed
  - resource "local_file" "greeting" {
      - content              = <<-EOT
            Hello, evident-gibbon!
        EOT -> null
      - content_base64sha256 = "vYUK9hgE6n37mPvSCep4Nps7fmLGagSZXpbAbEvnNnQ=" -> null
      - content_base64sha512 = "+Fpjcxxfy5sgYIDROR22Ym7kllDNG+vxoxzQpF2zHagfRGiksx69v2kjgtPiWThYDeQ4GjpUbvAhoikBMGIqZQ==" -> null
      - content_md5          = "a5c3a167735d4bf3c574e7ecae568718" -> null
      - content_sha1         = "4df785c26d5843117a115895e31894e9644a3294" -> null
      - content_sha256       = "bd850af61804ea7dfb98fbd209ea78369b3b7e62c66a04995e96c06c4be73674" -> null
      - content_sha512       = "f85a63731c5fcb9b206080d1391db6626ee49650cd1bebf1a31cd0a45db31da81f4468a4b31ebdbf692382d3e25938580de4381a3a546ef021a2290130622a65" -> null
      - directory_permission = "0777" -> null
      - file_permission      = "0777" -> null
      - filename             = "./greeting.txt" -> null
      - id                   = "4df785c26d5843117a115895e31894e9644a3294" -> null
    }

  # random_pet.name will be destroyed
  - resource "random_pet" "name" {
      - id        = "evident-gibbon" -> null
      - length    = 2 -> null
      - separator = "-" -> null
    }

Plan: 0 to add, 0 to change, 2 to destroy.

Do you really want to destroy all resources?
  Terraform will destroy all your managed infrastructure, as shown above.
  There is no undo. Only 'yes' will be accepted to confirm.

  Enter a value: yes

local_file.greeting: Destroying... [id=4df785c26d5843117a115895e31894e9644a3294]
local_file.greeting: Destruction complete after 0s
random_pet.name: Destroying... [id=evident-gibbon]
random_pet.name: Destruction complete after 0s

Destroy complete! Resources: 2 destroyed.
```

計画の行頭は `-` で、すべてのリソースが削除される。承認の文言は `apply` の `Do you want to perform these actions?` ではなく、`Do you really want to destroy all resources?` である。削除は取り消せないので、文言で注意を促している。

削除の順序は作成の逆である。`local_file.greeting` が `random_pet.name` を使っているので、使う側の `local_file.greeting` を先に削除し、そのあとに `random_pet.name` を削除する。

```console
$ ls
main.tf  terraform.tfstate  terraform.tfstate.backup
$ terraform state list
$ cat terraform.tfstate
{
  "version": 4,
  "terraform_version": "1.17.3",
  "serial": 6,
  "lineage": "0857e2c4-dd07-dcc2-6c55-026b9471fbcd",
  "outputs": {},
  "resources": [],
  "check_results": null
}
```

`greeting.txt` は消え、状態ファイルは、リソースが一つもない状態（`"resources": []`）になった。状態ファイルそのものは削除されずに残る。作業ディレクトリごと不要なら、`terraform destroy` のあとで、ディレクトリを消してよい。

実行する前に、何が削除されるかだけを見たいときは、`terraform plan -destroy` を使う。`terraform destroy` が最初に表示する計画と同じものを、承認を求めずに表示する。

## 設定から消して反映する

一部のものだけを削除したいときは、設定からそのブロックを消して、`terraform apply` を実行するのが基本の方法である。状態ファイルにあって、設定にないものは削除の対象になる。

`local_file.greeting` のブロックを、設定から消す。

```diff
-resource "local_file" "greeting" {
-  filename = "${path.module}/greeting.txt"
-  content  = "Hello, ${random_pet.name.id}!\n"
-}
```

```console
$ terraform apply
local_file.greeting: Refreshing state... [id=db3edfd0bb6e9dde5d8bcc58fd7cccf015c0eb20]
random_pet.name: Refreshing state... [id=exact-poodle]

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  - destroy

Terraform will perform the following actions:

  # local_file.greeting will be destroyed
  # (because local_file.greeting is not in configuration)
  - resource "local_file" "greeting" {
      - content              = <<-EOT
            Hello, exact-poodle!
        EOT -> null
      - content_base64sha256 = "I5ybUh3UeblaOo4GrC/43cdHNDdP/ndHHRZaxpZzXhI=" -> null
      - content_base64sha512 = "euJHqGFU1ICgOrhUldGUE7G1Vj4I28AEvFhxzIRw9hDfpTrhIKZx0eikeI6LB9L6dJtD1MyavWtiwMmC4h5abw==" -> null
      - content_md5          = "ed895f209a5086031333ccfcbf0ab745" -> null
      - content_sha1         = "db3edfd0bb6e9dde5d8bcc58fd7cccf015c0eb20" -> null
      - content_sha256       = "239c9b521dd479b95a3a8e06ac2ff8ddc74734374ffe77471d165ac696735e12" -> null
      - content_sha512       = "7ae247a86154d480a03ab85495d19413b1b5563e08dbc004bc5871cc8470f610dfa53ae120a671d1e8a4788e8b07d2fa749b43d4cc9abd6b62c0c982e21e5a6f" -> null
      - directory_permission = "0777" -> null
      - file_permission      = "0777" -> null
      - filename             = "./greeting.txt" -> null
      - id                   = "db3edfd0bb6e9dde5d8bcc58fd7cccf015c0eb20" -> null
    }

Plan: 0 to add, 0 to change, 1 to destroy.

Do you want to perform these actions?
  Terraform will perform the actions described above.
  Only 'yes' will be accepted to approve.

  Enter a value: yes

local_file.greeting: Destroying... [id=db3edfd0bb6e9dde5d8bcc58fd7cccf015c0eb20]
local_file.greeting: Destruction complete after 0s

Apply complete! Resources: 0 added, 0 changed, 1 destroyed.
```

`# (because local_file.greeting is not in configuration)` は、設定にないために削除される、という理由の説明である。`random_pet.name` は、設定にあるので残る。

## 指定したものを削除する

`-target` を使うと、設定をそのままにして、指定したものを削除できる。指定したものに依存するものも、いっしょに削除される。設定を消して `apply` する方法が使えないときの手段だが、警告が出るとおり、例外的な機能である。

```console
$ terraform destroy -target=local_file.greeting
random_pet.name: Refreshing state... [id=exact-poodle]
local_file.greeting: Refreshing state... [id=db3edfd0bb6e9dde5d8bcc58fd7cccf015c0eb20]

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  - destroy

Terraform will perform the following actions:

  # local_file.greeting will be destroyed
  - resource "local_file" "greeting" {
      - content              = <<-EOT
            Hello, exact-poodle!
        EOT -> null
      - content_base64sha256 = "I5ybUh3UeblaOo4GrC/43cdHNDdP/ndHHRZaxpZzXhI=" -> null
      - content_base64sha512 = "euJHqGFU1ICgOrhUldGUE7G1Vj4I28AEvFhxzIRw9hDfpTrhIKZx0eikeI6LB9L6dJtD1MyavWtiwMmC4h5abw==" -> null
      - content_md5          = "ed895f209a5086031333ccfcbf0ab745" -> null
      - content_sha1         = "db3edfd0bb6e9dde5d8bcc58fd7cccf015c0eb20" -> null
      - content_sha256       = "239c9b521dd479b95a3a8e06ac2ff8ddc74734374ffe77471d165ac696735e12" -> null
      - content_sha512       = "7ae247a86154d480a03ab85495d19413b1b5563e08dbc004bc5871cc8470f610dfa53ae120a671d1e8a4788e8b07d2fa749b43d4cc9abd6b62c0c982e21e5a6f" -> null
      - directory_permission = "0777" -> null
      - file_permission      = "0777" -> null
      - filename             = "./greeting.txt" -> null
      - id                   = "db3edfd0bb6e9dde5d8bcc58fd7cccf015c0eb20" -> null
    }

Plan: 0 to add, 0 to change, 1 to destroy.
╷
│ Warning: Resource targeting is in effect
│
│ You are creating a plan with the -target option, which means that the result
│ of this plan may not represent all of the changes requested by the current
│ configuration.
│
│ The -target option is not for routine use, and is provided only for
│ exceptional situations such as recovering from errors or mistakes, or when
│ Terraform specifically suggests to use it as part of an error message.
╵

Do you really want to destroy all resources?
  Terraform will destroy all your managed infrastructure, as shown above.
  There is no undo. Only 'yes' will be accepted to confirm.

  Enter a value: yes

local_file.greeting: Destroying... [id=db3edfd0bb6e9dde5d8bcc58fd7cccf015c0eb20]
local_file.greeting: Destruction complete after 0s
╷
│ Warning: Applied changes may be incomplete
│
│ The plan was created with the -target option in effect, so some changes
│ requested in the configuration may have been ignored and the output values
│ may not be fully updated. Run the following command to verify that no other
│ changes are pending:
│     terraform plan
│
│ Note that the -target option is not suitable for routine use, and is provided
│ only for exceptional situations such as recovering from errors or mistakes,
│ or when Terraform specifically suggests to use it as part of an error
│ message.
╵

Destroy complete! Resources: 1 destroyed.
```

警告は、この計画が設定の全体を反映したものではないと伝えている。`local_file.greeting` に依存するものはないので、削除されるのはそれだけである。`random_pet.name` は残り、設定にある `local_file.greeting` は、次に `terraform plan` を実行すると、また作る計画に出てくる。`-target` で状態と設定がずれたままにすると、あとの作業が分かりにくくなる。

## 削除を防ぐ

消してはいけないものには `lifecycle` ブロックの `prevent_destroy = true` を付ける。そのリソースを削除する計画は、エラーで止まる（[「`lifecycle`: 作り直しと削除の振る舞いを変える」](../resources/lifecycle.md)）。

## 主なオプション

`terraform destroy` は、`apply` のオプションのうち、`-destroy`、`-refresh-only`、`-replace` を除いたものを受け付ける。計画ファイルは受け取れない。`-auto-approve` を付けると承認を省ける。ただし、削除は取り消せないので、自動化の中でも、削除の対象を確かめてから使う。
