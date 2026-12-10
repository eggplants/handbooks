# `terraform apply`: 計画を反映する

`terraform apply` は、計画を立て、承認を得て、実際に反映し、結果を状態ファイルに書く。実際にものを作り、変え、消すのは、`apply` と `destroy` である。あとの章で扱う `terraform test` も、既定では実物を作って消す。

## 反映する

前のページまでと同じ、`random_pet` と `local_file` の設定を使う。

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

`terraform init` を済ませたら、`terraform apply` を実行する。

```console
$ terraform apply

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  + create

Terraform will perform the following actions:

  # local_file.greeting will be created
  + resource "local_file" "greeting" {
      + content              = (known after apply)
      + content_base64sha256 = (known after apply)
      + content_base64sha512 = (known after apply)
      + content_md5          = (known after apply)
      + content_sha1         = (known after apply)
      + content_sha256       = (known after apply)
      + content_sha512       = (known after apply)
      + directory_permission = "0777"
      + file_permission      = "0777"
      + filename             = "./greeting.txt"
      + id                   = (known after apply)
    }

  # random_pet.name will be created
  + resource "random_pet" "name" {
      + id        = (known after apply)
      + length    = 2
      + separator = "-"
    }

Plan: 2 to add, 0 to change, 0 to destroy.

Do you want to perform these actions?
  Terraform will perform the actions described above.
  Only 'yes' will be accepted to approve.

  Enter a value: yes

random_pet.name: Creating...
random_pet.name: Creation complete after 0s [id=sweet-whippet]
local_file.greeting: Creating...
local_file.greeting: Creation complete after 0s [id=791946fc4636bbae11d56a21918cd4d66fd10676]

Apply complete! Resources: 2 added, 0 changed, 0 destroyed.
```

`apply` は、まず `plan` と同じ計画を表示し、そのあとで承認を求める。`yes` と入力したときだけ反映が始まる。それ以外の入力では、何も変えずに中止する。

反映の最中はリソースごとに、`Creating...` と `Creation complete` が出る。`[id=...]` は、プロバイダーが付けた、そのリソースの識別子である。`random_pet.name` が先に作られ、`local_file.greeting` はあとに作られる。`local_file.greeting` が、`random_pet.name` の値を使うので、順番が決まるからである（[「参照と依存関係」](../resources/dependencies.md)）。最後の `Apply complete! Resources: 2 added, 0 changed, 0 destroyed.` で、結果の数が分かる。

実際にできたものを見る。

```console
$ cat greeting.txt
Hello, sweet-whippet!
$ ls
greeting.txt  main.tf  terraform.tfstate
```

`greeting.txt` に加えて、`terraform.tfstate` が増えている。状態ファイルである。`terraform show` は、状態ファイルの内容を人が読める形で表示する。

```console
$ terraform show
# local_file.greeting:
resource "local_file" "greeting" {
    content              = <<-EOT
        Hello, sweet-whippet!
    EOT
...
    directory_permission = "0777"
    file_permission      = "0777"
    filename             = "./greeting.txt"
    id                   = "791946fc4636bbae11d56a21918cd4d66fd10676"
}

# random_pet.name:
resource "random_pet" "name" {
    id        = "sweet-whippet"
    length    = 2
    separator = "-"
}
```

## 何度実行しても同じ結果になる

もう一度 `terraform apply` を実行する。

```console
$ terraform apply
random_pet.name: Refreshing state... [id=sweet-whippet]
local_file.greeting: Refreshing state... [id=791946fc4636bbae11d56a21918cd4d66fd10676]

No changes. Your infrastructure matches the configuration.

Terraform has compared your real infrastructure against your configuration and
found no differences, so no changes are needed.

Apply complete! Resources: 0 added, 0 changed, 0 destroyed.
```

状態ファイルの記録と、実際のものと、設定が一致しているので、何もしない。`random_pet.name` の名前も変わらない。乱数で決まった名前が状態ファイルに記録されているからである。このように、同じ設定に対して何度実行しても、結果が変わらないことを冪等（べきとう）という。

## 設定を変えて反映する

ファイルに書く文章を変えて、反映する。

```diff
 resource "local_file" "greeting" {
   filename = "${path.module}/greeting.txt"
-  content  = "Hello, ${random_pet.name.id}!\n"
+  content  = "Hi, ${random_pet.name.id}!\n"
 }
```

```console
$ terraform apply
random_pet.name: Refreshing state... [id=sweet-whippet]
local_file.greeting: Refreshing state... [id=791946fc4636bbae11d56a21918cd4d66fd10676]

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
-/+ destroy and then create replacement

Terraform will perform the following actions:

  # local_file.greeting must be replaced
-/+ resource "local_file" "greeting" {
      ~ content              = <<-EOT # forces replacement
          - Hello, sweet-whippet!
          + Hi, sweet-whippet!
        EOT
      ~ content_base64sha256 = "c89XctOcksPQNYoi8uiKVnWBZ/jyUzARINPi3YXRlN4=" -> (known after apply)
      ~ content_base64sha512 = "/um4KOLpmPlo3Z2n2y0V4/1AKQudRz1um/cUsw9izYBPAexDjXh8EfBgAHoCfQk4szTp2qoQGN2PYUTShwtAIA==" -> (known after apply)
      ~ content_md5          = "543689d9cf7b0a60b1aaf2c39fa87b4d" -> (known after apply)
      ~ content_sha1         = "791946fc4636bbae11d56a21918cd4d66fd10676" -> (known after apply)
      ~ content_sha256       = "73cf5772d39c92c3d0358a22f2e88a56758167f8f253301120d3e2dd85d194de" -> (known after apply)
      ~ content_sha512       = "fee9b828e2e998f968dd9da7db2d15e3fd40290b9d473d6e9bf714b30f62cd804f01ec438d787c11f060007a027d0938b334e9daaa1018dd8f6144d2870b4020" -> (known after apply)
      ~ id                   = "791946fc4636bbae11d56a21918cd4d66fd10676" -> (known after apply)
        # (3 unchanged attributes hidden)
    }

Plan: 1 to add, 0 to change, 1 to destroy.

Do you want to perform these actions?
  Terraform will perform the actions described above.
  Only 'yes' will be accepted to approve.

  Enter a value: yes

local_file.greeting: Destroying... [id=791946fc4636bbae11d56a21918cd4d66fd10676]
local_file.greeting: Destruction complete after 0s
local_file.greeting: Creating...
local_file.greeting: Creation complete after 0s [id=7fbba5fb3523e8f6c1bbb4516517f2d3856ebb78]

Apply complete! Resources: 1 added, 0 changed, 1 destroyed.
```

`local_file.greeting` だけが作り直され、`random_pet.name` には触れていない。`Destroying...` と `Destruction complete` のあとに、`Creating...` と `Creation complete` が続くのは、`content` の変更が作り直しを要するためである。`Apply complete!` の行は `1 added, 0 changed, 1 destroyed` と数える。

## 確認を省く

`-auto-approve` を付けると、承認を求めずに反映する。

```console
$ terraform apply -auto-approve
random_pet.name: Refreshing state... [id=sweet-whippet]
local_file.greeting: Refreshing state... [id=7fbba5fb3523e8f6c1bbb4516517f2d3856ebb78]

No changes. Your infrastructure matches the configuration.

Terraform has compared your real infrastructure against your configuration and
found no differences, so no changes are needed.

Apply complete! Resources: 0 added, 0 changed, 0 destroyed.
```

差がなければ何も起きない。差があれば、計画を表示したあと、確認なしで反映が始まる。対話で試すときに使うなら便利だが、計画を読む機会を捨てることになる。自動化ではあらかじめ計画を保存して、その計画を `apply` に渡す形が安全である（[「`-out`: 計画を保存して反映する」](../run/plan-file.md)）。

## 途中で失敗したとき

`apply` は、全体を一括で取り消せる単位としては扱わない。リソースごとに、依存の順に反映する（依存のないものは同時に反映する）ので、途中で失敗しても、そこまでに作ったものは取り消されずに残る。失敗の様子を見るために、`broken` ディレクトリを作って `terraform init` を済ませ、その中の書き込めない `locked` ディレクトリにファイルを作らせてみる。

```console
$ cd ..
$ mkdir broken
$ cd broken
$ mkdir locked
$ chmod 555 locked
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
  filename = "${path.module}/locked/greeting.txt"
  content  = "Hello, ${random_pet.name.id}!\n"
}
```

```console
$ terraform apply -auto-approve

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  + create

Terraform will perform the following actions:

  # local_file.greeting will be created
  + resource "local_file" "greeting" {
      + content              = (known after apply)
      + content_base64sha256 = (known after apply)
      + content_base64sha512 = (known after apply)
      + content_md5          = (known after apply)
      + content_sha1         = (known after apply)
      + content_sha256       = (known after apply)
      + content_sha512       = (known after apply)
      + directory_permission = "0777"
      + file_permission      = "0777"
      + filename             = "./locked/greeting.txt"
      + id                   = (known after apply)
    }

  # random_pet.name will be created
  + resource "random_pet" "name" {
      + id        = (known after apply)
      + length    = 2
      + separator = "-"
    }

Plan: 2 to add, 0 to change, 0 to destroy.
random_pet.name: Creating...
random_pet.name: Creation complete after 0s [id=super-caiman]
local_file.greeting: Creating...
╷
│ Error: Create local file error
│
│   with local_file.greeting,
│   on main.tf line 18, in resource "local_file" "greeting":
│   18: resource "local_file" "greeting" {
│
│ An unexpected error occurred while writing the file
│
│ +Original Error: open ./locked/greeting.txt: permission denied
╵
```

`random_pet.name` は作られ、`local_file.greeting` が失敗した。エラーには原因（書き込みの権限がない）と、失敗したリソースの場所が出ている。状態ファイルには、作れたものが記録されている。

```console
$ terraform state list
random_pet.name
```

`terraform state list` は、状態ファイルに記録されているリソースの一覧を表示する。失敗した `local_file.greeting` は載っていない。原因を取り除いて、もう一度 `apply` を実行すると、残りの作業だけが行われる。ただし、これは、ものを作れなかった失敗の場合である。作ったあとで失敗したもの（プロビジョナーの失敗など）は、`tainted` として状態に残り、次の `apply` は、それを削除して作り直す。

```console
$ chmod 755 locked
$ terraform apply -auto-approve
random_pet.name: Refreshing state... [id=super-caiman]

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  + create

Terraform will perform the following actions:

  # local_file.greeting will be created
  + resource "local_file" "greeting" {
      + content              = <<-EOT
            Hello, super-caiman!
        EOT
      + content_base64sha256 = (known after apply)
      + content_base64sha512 = (known after apply)
      + content_md5          = (known after apply)
      + content_sha1         = (known after apply)
      + content_sha256       = (known after apply)
      + content_sha512       = (known after apply)
      + directory_permission = "0777"
      + file_permission      = "0777"
      + filename             = "./locked/greeting.txt"
      + id                   = (known after apply)
    }

Plan: 1 to add, 0 to change, 0 to destroy.
local_file.greeting: Creating...
local_file.greeting: Creation complete after 0s [id=04f4a0d528cd5e1a6a4f8dd18b81fcfaebe08b74]

Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
```

`random_pet.name` は、すでにあるので、そのままである。`Resources: 1 added` と数えるのは、`local_file.greeting` だけである。

## 主なオプション

計画に関するオプション（`-var`、`-replace`、`-target`、`-refresh-only` など）は、[「`terraform plan`: 変更の計画を見る」](plan.md)にまとめた。`apply` には、さらに次のオプションがある。

| オプション | 働き |
|---|---|
| `PLANFILE`（引数） | 保存した計画を、確認なしで反映する |
| `-auto-approve` | 承認の入力を省く |
| `-destroy` | 管理しているものをすべて削除する（`terraform destroy` と同じ） |
| `-refresh-only` | 状態の記録だけを実物に合わせる。実物は変えない |
| `-backup=PATH` | 反映の前の状態ファイルの控えを置く場所 |
| `-input=false` | 変数の値などの入力を求めない。承認の質問は残るので、省くには `-auto-approve` か保存した計画を使う |
| `-compact-warnings` | エラーがないときの警告を、要約だけで表示する |
| `-lock=false`、`-lock-timeout=DURATION` | 状態のロックを取らない、または取れるまで、指定した時間を上限に待つ |
| `-parallelism=N` | 同時に反映する数。既定は 10 |
