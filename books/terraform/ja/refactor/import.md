# `import`: 既存のものを取り込む

Terraform の外で作られたリソースを、Terraform の管理に加えたいことがある。コンソールから手で作ったサーバー、別のツールで作ったネットワーク、状態を失ったリソース。そうしたリソースは、実物が存在するのに、状態には記録がない。`import` ブロックは実物と、設定の中のリソースを結び付けて、状態に記録する。

`import` ブロックの引数は、次のとおりである。`id` と `identity` は、どちらか一つが必須である。

| 引数 | 意味 |
|---|---|
| `to` | 取り込み先の、リソースのアドレス（必須） |
| `id` | 取り込む実物を指す識別子 |
| `identity` | `id` のかわりに、アイデンティティで実物を指す |
| `for_each` | 一つのブロックで、複数の実物を取り込む |
| `provider` | 取り込みに使うプロバイダー設定を、別名で選ぶ |

`id` の形はリソースの種類ごとに違う。サーバーなら、そのサーバーの ID である。どんな形かはプロバイダーのドキュメントの、リソースの「Import」の節に書かれている。

本書の実行例は手元で完結させるために、外の世界の実物を使わない。代わりに、識別子の文字列から、状態を復元できるリソースを使う。`time_static` は、識別子が RFC 3339 の時刻の文字列である。`random_integer` は、`結果,最小値,最大値` の形の文字列である。

## `import` ブロックで取り込む

```console
$ mkdir import-demo
$ cd import-demo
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

import {
  to = random_integer.dice
  id = "4,1,6"
}

resource "random_integer" "dice" {
  min = 1
  max = 6
}
```

取り込む実物に対応する、`resource` ブロックを、設定に書いておく。引数は実物の属性と、同じにする。

```console
$ terraform plan -no-color | sed -n '/Terraform will perform/,/^Plan:/p'
Terraform will perform the following actions:

  # random_integer.dice will be imported
    resource "random_integer" "dice" {
        id     = "4"
        max    = 6
        min    = 1
        result = 4
    }

Plan: 1 to import, 0 to add, 0 to change, 0 to destroy.
```

`will be imported` が、取り込みの表示である。`Plan: 1 to import, 0 to add, 0 to change, 0 to destroy.` は、取り込むだけで、実物には何もしないことを示している。反映する。

```console
$ terraform apply -auto-approve -no-color | grep -E 'Import|Apply complete'
random_integer.dice: Importing... [id=4,1,6]
random_integer.dice: Import complete [id=4,1,6]
Apply complete! Resources: 1 imported, 0 added, 0 changed, 0 destroyed.
$ terraform state list
random_integer.dice
$ terraform plan -no-color | grep -E 'No changes|^Plan:'
No changes. Your infrastructure matches the configuration.
```

取り込み後の `plan` が `No changes` になった。設定と実物が、一致している。

## 取り込む実物と設定の差を確かめる

取り込む実物の属性が、設定と食い違っていると、`plan` に、取り込みだけでなく、書き換えや作り直しの差も出る。食い違いを、設定の側で直す。直さないまま `apply` すると、実物が書き換えられたり、作り直されたりする。

```console
$ cd ..
$ mkdir import-mismatch
$ cd import-mismatch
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

import {
  to = random_integer.dice
  id = "4,1,6"
}

resource "random_integer" "dice" {
  min = 1
  max = 10
}
```

最大値が取り込む実物（`6`）と、設定（`10`）で違う。

```console
$ terraform plan -no-color | sed -n '/Terraform will perform/,/^Plan:/p'
Terraform will perform the following actions:

  # random_integer.dice must be replaced
  # (imported from "4,1,6")
  # Warning: this will destroy the imported resource
-/+ resource "random_integer" "dice" {
      ~ id     = "4" -> (known after apply)
      ~ max    = 6 -> 10 # forces replacement
        min    = 1
      ~ result = 4 -> (known after apply)
    }

Plan: 1 to import, 1 to add, 0 to change, 1 to destroy.
```

`# Warning: this will destroy the imported resource` と、`forces replacement` が出ている。取り込んだ実物を、そのまま作り直して、新しい値で置き換える計画である。取り込みたいのは、いまの実物なので、設定を、実物に合わせる。

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
  }
}

import {
  to = random_integer.dice
  id = "4,1,6"
}

resource "random_integer" "dice" {
  min = 1
  max = 6
}
```

```console
$ terraform plan -no-color | grep -E '^Plan:'
Plan: 1 to import, 0 to add, 0 to change, 0 to destroy.
```

## 設定を生成する

取り込む実物の属性が多いと、`resource` ブロックを、手で書くのは大変である。`terraform plan -generate-config-out=ファイル名` を付けると、`import` ブロックの実物を読んで、`resource` ブロックを、ファイルに書き出す。書き出されるのは、設定に `resource` ブロックがない取り込み先だけである。対象は、ルートモジュールのリソースに限られ、`for_each` を使う `import` ブロックには使えない（その `resource` ブロックは、手で書く）。出力先のファイルがすでにあると、`Target generated file already exists` というエラーで止まる。

```console
$ cd ..
$ mkdir import-generate
$ cd import-generate
```

```hcl
terraform {
  required_providers {
    time = {
      source  = "hashicorp/time"
      version = "~> 0.14"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
  }
}

import {
  to = time_static.launch
  id = "2026-12-02T00:00:00Z"
}

import {
  to = random_integer.dice
  id = "4,1,6"
}
```

```console
$ terraform plan -generate-config-out=generated.tf -no-color | grep -E 'will be imported|^Plan:|Warning'
  # random_integer.dice will be imported
  # time_static.launch will be imported
Plan: 2 to import, 0 to add, 0 to change, 0 to destroy.
Warning: Config generation is experimental
$ cat generated.tf
# __generated__ by Terraform
# Please review these resources and move them into your main configuration files.

# __generated__ by Terraform from "4,1,6"
resource "random_integer" "dice" {
  keepers = null
  max     = 6
  min     = 1
  seed    = null
}

# __generated__ by Terraform from "2026-12-02T00:00:00Z"
resource "time_static" "launch" {
  rfc3339  = "2026-12-02T00:00:00Z"
  triggers = {}
}
```

`generated.tf` に、取り込み先の `resource` ブロックが書かれた。警告のとおり、この機能は実験的である。生成された設定はそのまま使わずに、内容を確かめてから、本来の設定ファイルに移す。`keepers = null` や `seed = null` のように、値が `null` の引数まで書き出されているので、不要な行は消してよい。

```console
$ terraform apply -auto-approve -no-color | grep -E 'Apply complete'
Apply complete! Resources: 2 imported, 0 added, 0 changed, 0 destroyed.
$ terraform plan -no-color | grep -E 'No changes|^Plan:'
No changes. Your infrastructure matches the configuration.
```

## 複数を取り込む

`import` ブロックにも、`for_each` が使える。同じ種類の実物を、まとめて取り込むときに使う。

```console
$ cd ..
$ mkdir import-each
$ cd import-each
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

locals {
  dice = {
    a = "3,1,6"
    b = "5,1,6"
  }
}

import {
  for_each = local.dice
  to       = random_integer.dice[each.key]
  id       = each.value
}

resource "random_integer" "dice" {
  for_each = local.dice
  min      = 1
  max      = 6
}
```

```console
$ terraform plan -no-color | grep -E '^  # |^Plan:'
  # random_integer.dice["a"] will be imported
  # random_integer.dice["b"] will be imported
Plan: 2 to import, 0 to add, 0 to change, 0 to destroy.
```

## `terraform import` コマンド

`import` ブロックがなかった時代は、`terraform import ADDR ID` というコマンドで、取り込んでいた。コマンドは実行したその場で、状態を書き換える。計画は表示されず、取り込みの結果は設定のレビューに残らない。いまは `import` ブロックを使う。

```console
$ cd ..
$ mkdir import-cli
$ cd import-cli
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

resource "random_integer" "dice" {
  min = 1
  max = 6
}
```

```console
$ terraform import random_integer.dice 4,1,6
random_integer.dice: Importing from ID "4,1,6"...
random_integer.dice: Import prepared!
  Prepared random_integer for import
random_integer.dice: Refreshing state... [id=4]

Import successful!

The resources that were imported are shown above. These resources are now in
your Terraform state and will henceforth be managed by Terraform.
```
