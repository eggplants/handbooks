# `-replace`: 作り直す

実物が壊れたとき、あるいは設定を変えずに、リソースを新しく作り直したいときがある。そのたびに、設定のどこかを書き換えて作り直しを起こす必要はない。`plan` と `apply` に `-replace=アドレス` を付けると、そのリソースを、削除して作り直す計画ができる。

![-replace を指定した random_pet.a は、削除してから作り直される。a の id を triggers_replace で参照する b も作り直され、input で参照する d は、その場で更新される。a を参照しない c は、そのまま残る](../images/replace.svg)

## 作り直しを指定する

`random_pet.a` を作り直したときに、それを参照する二つのリソースがどう変わるかを見る。`terraform_data.b` は、`triggers_replace` で、`terraform_data.d` は、`input` で、`random_pet.a` の `id` を参照する。

```console
$ mkdir replace-demo
$ cd replace-demo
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

resource "random_pet" "a" {}

resource "terraform_data" "b" {
  triggers_replace = random_pet.a.id
}

resource "terraform_data" "d" {
  input = random_pet.a.id
}

resource "random_pet" "c" {
  for_each = toset(["x", "y"])
}
```

```console
$ terraform plan -replace=random_pet.a -no-color | sed -n '/Terraform will perform/,/^Plan:/p'
Terraform will perform the following actions:

  # random_pet.a will be replaced, as requested
-/+ resource "random_pet" "a" {
      ~ id        = "crack-maggot" -> (known after apply)
        # (2 unchanged attributes hidden)
    }

  # terraform_data.b must be replaced
-/+ resource "terraform_data" "b" {
      ~ id               = "5e3e0b1e-c44b-3845-c631-15c43951c943" -> (known after apply)
      ~ triggers_replace = "crack-maggot" -> (known after apply) # forces replacement
    }

  # terraform_data.d will be updated in-place
  ~ resource "terraform_data" "d" {
        id     = "db303056-338c-41ee-30d5-373b35cad0ec"
      ~ input  = "crack-maggot" -> (known after apply)
      ~ output = "crack-maggot" -> (known after apply)
    }

Plan: 2 to add, 1 to change, 2 to destroy.
```

`random_pet.a` に `will be replaced, as requested` が付いた。`-/+` は、削除して作ることを表している。

`terraform_data.b` は、指定していないのに、`must be replaced` になった。`a` が作り直されると、`id` が変わる（`known after apply`）。`triggers_replace` は、値が変わると、リソースの作り直しを要求する属性なので、`b` も作り直される。

`terraform_data.d` は、作り直されない。`input` の値は変わるが、`input` は、値が変わっても、その場で更新できる属性である。参照を通して、ほかのリソースにも作り直しが広がるのは、参照する属性が作り直しを要求する属性のときだけである。属性を参照していなくても、`replace_triggered_by` を付けたリソースは、指定したリソースが作り直されると、作り直される（[「`lifecycle`: 作り直しと削除の振る舞いを変える」](../resources/lifecycle.md)）。

`-replace` は、`plan` にも `apply` にも付けられる。ただし、計画ファイルを渡す `apply` は、`-replace` を付けても無視する（エラーにも警告にもならない）。作り直しは、計画ファイルを作る `plan` に付ける。複数のリソースを作り直すときは、`-replace` を、何度も書く。

## インスタンスを指定する

`count` や `for_each` で作ったリソースはインスタンスのアドレスで指定する。アドレスには、`["x"]` のような引用符が入るので、シェルに解釈されないように、全体を引用符で囲む。

```console
$ terraform apply -auto-approve -replace='random_pet.c["x"]' -no-color | grep -E 'replaced|Destroying|Creating|Apply complete'
  # random_pet.c["x"] will be replaced, as requested
random_pet.c["x"]: Destroying... [id=united-husky]
random_pet.c["x"]: Creating...
Apply complete! Resources: 1 added, 0 changed, 1 destroyed.
```

`random_pet.c["y"]` は、そのまま残っている。指定した一つだけが作り直された。

## 存在しないアドレスは、エラーにならない

書き方が正しいアドレスなら、該当するリソースが存在しなくても、Terraform はエラーも警告も出さない。ただ、作り直しの対象が無いまま、計画を立てる。

```console
$ terraform plan -replace=random_pet.zzz -no-color | grep -E 'No changes|Plan:'
No changes. Your infrastructure matches the configuration.
```

`No changes` のまま、終了コード 0 で終わる。自動化に組み込むときは、`plan` の出力で、意図した作り直しが計画に入っているかを確かめる。

書き方そのものが誤っているアドレス（`zzz` のようにリソースの形をしていないもの）は、`Invalid force-replace address` というエラーになる。`count` や `for_each` のリソースを、キーなしで指定したときは、`Incompletely-matched force-replace resource instance` という警告が出る。

## ほかの計画の種類とは組み合わせられない

`-replace` は、通常の計画でだけ使える。`-destroy` や `-refresh-only` と一緒に指定すると、エラーになる。

```console
$ terraform plan -destroy -replace=random_pet.a -no-color

Error: Unsupported plan mode

Forcing resource instance replacement (with -replace=...) is allowed only in
normal planning mode.
```

## `terraform taint` で印を付ける

`terraform taint` は、リソースに「壊れている」という印を、状態に書き込む。印が付いたリソースは、次の `plan` で、作り直しの対象になる。

```console
$ terraform taint random_pet.a
Resource instance random_pet.a has been marked as tainted.
$ terraform plan -no-color | sed -n '/Terraform will perform/,/^Plan:/p'
Terraform will perform the following actions:

  # random_pet.a is tainted, so must be replaced
-/+ resource "random_pet" "a" {
      ~ id        = "crack-maggot" -> (known after apply)
        # (2 unchanged attributes hidden)
    }

  # terraform_data.b must be replaced
-/+ resource "terraform_data" "b" {
      ~ id               = "5e3e0b1e-c44b-3845-c631-15c43951c943" -> (known after apply)
      ~ triggers_replace = "crack-maggot" -> (known after apply) # forces replacement
    }

  # terraform_data.d will be updated in-place
  ~ resource "terraform_data" "d" {
        id     = "db303056-338c-41ee-30d5-373b35cad0ec"
      ~ input  = "crack-maggot" -> (known after apply)
      ~ output = "crack-maggot" -> (known after apply)
    }

Plan: 2 to add, 1 to change, 2 to destroy.
```

`is tainted, so must be replaced` が、印の付いたリソースの表示である。印は `terraform untaint` で外せる。

```console
$ terraform untaint random_pet.a
Resource instance random_pet.a has been successfully untainted.
$ terraform plan -no-color | grep -E 'No changes|^Plan:'
No changes. Your infrastructure matches the configuration.
```

`taint` は、状態を、その場で書き換える。状態を共有していると、印を付けたあとに、別の人が `apply` を実行したときも、作り直しが実行される。`-replace` は、状態に印を残さず、その `plan` と `apply` だけで有効になる。作り直しをそのとき 1 回だけにしたいときは、`-replace` を使う。
