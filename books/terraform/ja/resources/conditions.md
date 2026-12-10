# `precondition` / `postcondition` / `check`: 前提と結果を確かめる

設定が前提にしていることや、反映した結果が満たすべきことを、設定の中に書いて、`plan` や `apply` のたびに確かめられる。確かめ方は三つある。

| 書き方 | 置く場所 | 失敗したとき |
|---|---|---|
| `precondition` | `lifecycle` ブロック、`output` ブロック | エラーにして、止める |
| `postcondition` | `lifecycle` ブロック | エラーにして、止める |
| `check` | トップレベル | 警告を出すだけで、止めない |

`terraform plan -refresh-only` の実行中は、`precondition` と `postcondition` の失敗もエラーではなく警告になる。

## `precondition`: 作る前に確かめる

`precondition` は、リソースを作ったり、更新したりする前に評価する。変更のない `plan` や `apply` でも、毎回評価する。`condition` が `true` にならなければ、`error_message` をエラーにして止まる。ほかのリソースの値がこのリソースの前提を満たしているかを確かめるときに使う。

```console
$ mkdir conditions
$ cd conditions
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

  lifecycle {
    precondition {
      condition     = random_pet.name.length >= 3
      error_message = "The name needs at least 3 words."
    }
  }
}
```

```console
$ terraform plan

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  + create

Terraform planned the following actions, but then encountered a problem:

  # random_pet.name will be created
  + resource "random_pet" "name" {
      + id        = (known after apply)
      + length    = 2
      + separator = "-"
    }

Plan: 1 to add, 0 to change, 0 to destroy.
╷
│ Error: Resource precondition failed
│
│   on main.tf line 24, in resource "local_file" "greeting":
│   24:       condition     = random_pet.name.length >= 3
│     ├────────────────
│     │ random_pet.name.length is 2
│
│ The name needs at least 3 words.
╵
```

エラーは失敗した条件の場所と、条件の式に使った値（`random_pet.name.length is 2`）と、書いておいた `error_message` を示している。値が計画の時点で決まっていれば、`plan` の時点で失敗する。作ったあとに決まる値を使う条件は、`apply` の途中で評価されて、そこで失敗する。

## `postcondition`: 作ったあとに確かめる

`postcondition` は、リソースやデータソースの、作成や読み取りが終わったあとに評価する。計画の段階でも、値が分かっていれば評価して、失敗すれば、計画がエラーで止まる。条件の式では `self` で、そのリソース自身の属性を参照できる。`data` ブロックでも使える。

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.9"
    }
  }
}

data "local_file" "motd" {
  filename = "${path.module}/motd.txt"

  lifecycle {
    postcondition {
      condition     = length(self.content) > 0
      error_message = "motd.txt is empty."
    }
  }
}
```

空の `motd.txt` を読ませる。

```console
$ ls -l motd.txt
-rw-r--r-- 1 alice alice 0 Dec  9 21:15 motd.txt
$ terraform plan
data.local_file.motd: Reading...
data.local_file.motd: Read complete after 0s [id=da39a3ee5e6b4b0d3255bfef95601890afd80709]

Planning failed. Terraform encountered an error while generating this plan.

╷
│ Error: Resource postcondition failed
│
│   on main.tf line 15, in data "local_file" "motd":
│   15:       condition     = length(self.content) > 0
│     ├────────────────
│     │ self.content is ""
│
│ motd.txt is empty.
╵
```

データソースは、読み取りが済むまで、中身が分からない。読んだあとの条件で、中身が期待どおりかを確かめられる。

## `check`: 警告で知らせる

`check` ブロックはリソースとは独立に、設定の外の事情を確かめる。条件が成り立たなくても、警告を出すだけで、`plan` も `apply` も止まらない。反映のあとで、環境が正しい状態かを知るために使う。

`check` ブロックの中には `assert` ブロックを書く。`assert` の条件が成り立たないと、`error_message` が警告になる。`check` ブロックの中にだけ使えるデータソースも書ける。外の状態を調べるデータソースが失敗しても、`check` の中なら、警告で済む。

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.9"
    }
  }
}

resource "terraform_data" "app" {
  input = "app"
}

check "motd_not_empty" {
  data "local_file" "motd" {
    filename = "${path.module}/motd.txt"
  }

  assert {
    condition     = length(data.local_file.motd.content) > 0
    error_message = "motd.txt is empty."
  }
}
```

```console
$ terraform apply -auto-approve
data.local_file.motd: Reading...
data.local_file.motd: Read complete after 0s [id=da39a3ee5e6b4b0d3255bfef95601890afd80709]

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  + create
 <= read (data resources)

Terraform will perform the following actions:

  # data.local_file.motd will be read during apply
  # (config will be reloaded to verify a check block)
 <= data "local_file" "motd" {
      + content_base64sha256 = "47DEQpj8HBSa+/TImW+5JCeuQeRkm5NMpJWZG3hSuFU="
      + content_base64sha512 = "z4PhNX7vuL3xVChQ1m2AB9Yg5AULVxXcg/SpIdNs6c5H0NE8XYXysP+DGNKHfuwvY7kxvUdBeoGlODJ6+SfaPg=="
      + content_md5          = "d41d8cd98f00b204e9800998ecf8427e"
      + content_sha1         = "da39a3ee5e6b4b0d3255bfef95601890afd80709"
      + content_sha256       = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
      + content_sha512       = "cf83e1357eefb8bdf1542850d66d8007d620e4050b5715dc83f4a921d36ce9ce47d0d13c5d85f2b0ff8318d2877eec2f63b931bd47417a81a538327af927da3e"
      + filename             = "./motd.txt"
      + id                   = "da39a3ee5e6b4b0d3255bfef95601890afd80709"
        # (2 unchanged attributes hidden)
    }

  # terraform_data.app will be created
  + resource "terraform_data" "app" {
      + id     = (known after apply)
      + input  = "app"
      + output = (known after apply)
    }

Plan: 1 to add, 0 to change, 0 to destroy.
terraform_data.app: Creating...
terraform_data.app: Creation complete after 0s [id=3f19a060-f48e-95fc-835e-8323d7bb1c0b]
data.local_file.motd: Reading...
data.local_file.motd: Read complete after 0s [id=da39a3ee5e6b4b0d3255bfef95601890afd80709]
╷
│ Warning: Check block assertion failed
│
│   on main.tf line 20, in check "motd_not_empty":
│   20:     condition     = length(data.local_file.motd.content) > 0
│     ├────────────────
│     │ data.local_file.motd.content is ""
│
│ motd.txt is empty.
╵

Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
```

警告は出たが、`terraform_data.app` は作られて、`Apply complete!` で終わった。警告の中で、`check` の名前（`motd_not_empty`）と、`error_message` が分かる。

## 使い分け

- そのリソースを作る前提なら、`precondition`。失敗したら、作らずに止めたい。
- そのリソースが作られたあとの結果なら、`postcondition`。結果が悪ければ、後続のリソースを作らずに止めたい。
- リソースと関係のない、環境の健全性の確認なら、`check`。結果を知らせるだけでよく、反映は止めたくない。

入力変数の値の確認は、`variable` ブロックの `validation` が受け持つ（[「`validation` / `sensitive` / `nullable`: 入力の条件を決める」](../values/validation.md)）。
