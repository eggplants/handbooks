# `resource`: 管理するものを宣言する

`resource` ブロックは Terraform に管理させるものを一つ宣言する。種類と名前は、`resource "<種類>" "<名前>"` の形で書く。種類はそのリソースを提供するプロバイダーの名前で始まる（`local_file` なら `local`）。

## 宣言する

```console
$ mkdir demo
$ cd demo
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

`random_pet.name` を、`local_file.greeting` の `content` が参照している。リソースの値を参照するときは、`<種類>.<名前>.<属性>` と書く。この設定は、`terraform init` と `terraform apply` で反映したものとして、次へ進む。

## 引数と属性

ブロックの本体に書くものを引数、リソースが持つ値を属性という。引数は、書く人が設定する値である。属性は引数に加えて、リソースを作ったあとにプロバイダーが決める値（`id` など）を含む。参照できるのは属性で、引数も属性として参照できる。

`terraform state show` は、状態ファイルに記録された、あるリソースのすべての属性を表示する。

```console
$ terraform state show random_pet.name
# random_pet.name:
resource "random_pet" "name" {
    id        = "heroic-gelding"
    length    = 2
    separator = "-"
}
$ terraform state show local_file.greeting
# local_file.greeting:
resource "local_file" "greeting" {
    content              = <<-EOT
        Hello, heroic-gelding!
    EOT
...
    directory_permission = "0777"
    file_permission      = "0777"
    filename             = "./greeting.txt"
    id                   = "3b5b842969f37db58acce6f3b359a6a4f50ea4ab"
}
```

`random_pet.name` の `length` と `separator` が引数で、`id` が、作ったあとに決まった属性である。`separator` は書かなかったが、プロバイダーが既定値 `"-"` を補って、属性として記録している。`local_file.greeting` の `content_sha1`（出力では省略した）や `id` も作ったあとに決まる属性である。

ほかのリソースの属性を引数に使うと、`terraform` は、参照している側が参照されている側に依存するものとして、作る順番を決める（[「参照と依存関係」](dependencies.md)）。

## リソースのアドレス

状態ファイルや、`-target` や `-replace` のようなオプションは、リソースを**アドレス**で指す。アドレスは設定の中の名前を、そのまま並べた形である。

| アドレス | 指すもの |
|---|---|
| `local_file.greeting` | ルートモジュールのリソース |
| `local_file.files[0]` | `count` で作った、0 番のインスタンス |
| `local_file.files["a"]` | `for_each` で作った、キー `"a"` のインスタンス |
| `module.app.local_file.greeting` | モジュール `app` の中のリソース |
| `data.local_file.motd` | データソース |

シェルで、ダブルクォートを含むアドレスを渡すときは、全体をシングルクォートで囲む（`'local_file.files["a"]'`）。

## すべてのリソースが受け付ける引数

プロバイダーが決める引数のほかに、すべてのリソースで同じように使える引数がある。メタ引数と呼ぶ。

| メタ引数 | 働き | 章 |
|---|---|---|
| `depends_on` | 明示的な依存関係を足す | [「参照と依存関係」](dependencies.md) |
| `count` | 同じ設定のインスタンスを、数を指定して作る | [「`count` / `for_each`: 同じものを複数作る」](count-for-each.md) |
| `for_each` | マップや集合の要素ごとにインスタンスを作る | [「`count` / `for_each`: 同じものを複数作る」](count-for-each.md) |
| `provider` | 複数ある設定のうち、どのプロバイダーを使うか | [「`required_providers`: プロバイダーの要件を書く」](../providers/requirements.md) |
| `lifecycle` | 作り直しや削除の振る舞いを変える | [「`lifecycle`: 作り直しと削除の振る舞いを変える」](lifecycle.md) |

## `terraform_data`: 値を状態に持つだけのリソース

`terraform_data` は、`terraform` に組み込まれたリソースで、何も作らない。`input` に渡した値を `output` として返し、状態に記録する。ほかのリソースを作り直すきっかけを作ったり、値を一度決めて固定したりするときに使う。

| 属性 | 種類 | 働き |
|---|---|---|
| `input` | 引数 | 状態に持たせる値。どんな型でもよい |
| `output` | 属性 | `input` と同じ値。`input` を変えると、再計算される |
| `triggers_replace` | 引数 | この値が変わると、リソースを作り直す |
| `id` | 属性 | リソースごとに決まる識別子 |

`triggers_replace` を使った例を見る。

```console
$ cd ..
$ mkdir tdata
$ cd tdata
```

```hcl
resource "terraform_data" "release" {
  triggers_replace = "2026-12"
  input            = "first release"
}

output "result" {
  value = terraform_data.release.output
}
```

```console
$ terraform apply -auto-approve

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  + create

Terraform will perform the following actions:

  # terraform_data.release will be created
  + resource "terraform_data" "release" {
      + id               = (known after apply)
      + input            = "first release"
      + output           = (known after apply)
      + triggers_replace = "2026-12"
    }

Plan: 1 to add, 0 to change, 0 to destroy.

Changes to Outputs:
  + result = (known after apply)
terraform_data.release: Creating...
terraform_data.release: Creation complete after 0s [id=3bf75aa6-e704-5286-845c-19ed26cb3a82]

Apply complete! Resources: 1 added, 0 changed, 0 destroyed.

Outputs:

result = "first release"
```

`output` ブロックは値を、`apply` のあとに表示する。次に、`triggers_replace` を変える。

```diff
 resource "terraform_data" "release" {
-  triggers_replace = "2026-12"
+  triggers_replace = "2027-01"
   input            = "first release"
 }
```

```console
$ terraform plan
terraform_data.release: Refreshing state... [id=3bf75aa6-e704-5286-845c-19ed26cb3a82]

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
-/+ destroy and then create replacement

Terraform will perform the following actions:

  # terraform_data.release must be replaced
-/+ resource "terraform_data" "release" {
      ~ id               = "3bf75aa6-e704-5286-845c-19ed26cb3a82" -> (known after apply)
      ~ output           = "first release" -> (known after apply)
      ~ triggers_replace = "2026-12" -> "2027-01"
        # (1 unchanged attribute hidden)
    }

Plan: 1 to add, 0 to change, 1 to destroy.

Changes to Outputs:
  ~ result = "first release" -> (known after apply)

───────────────────────────────────────────────────────────────────────────────

Note: You didn't use the -out option to save this plan, so Terraform can't
guarantee to take exactly these actions if you run "terraform apply" now.
```

`input` を変えたときは、その場で更新される。`triggers_replace` を変えると、`must be replaced` と `-/+` が示すとおり、作り直しになる。

古い設定には、`null` プロバイダーの `null_resource` で同じことをするものがある。`terraform_data` はプロバイダーの取得が要らず、`input` と `output` で値も持てるので、新しく書くなら `terraform_data` を使う。
