# `count` / `for_each`: 同じものを複数作る

似た設定のリソースを、書き並べずに、複数作りたいことがある。リソースに `count` か `for_each` を書くと、一つの `resource` ブロックから、複数のインスタンスを作れる。

![count は番号 0、1、2 でインスタンスを区別し、for_each はキーの名前で区別する。先頭の要素を消すと、count では残りの番号がずれ、for_each では消した要素だけが対象になる](../images/count-for-each.svg)

## `count`: 数を指定して作る

`count` には作る数を書く。インスタンスは 0 から始まる番号で区別する。式の中では `count.index` で、いま処理している番号を参照できる。

```console
$ mkdir by-count
$ cd by-count
```

```hcl
locals {
  names = ["alpha", "beta", "gamma"]
}

resource "terraform_data" "item" {
  count = length(local.names)
  input = local.names[count.index]
}
```

```console
$ terraform apply -auto-approve | grep -E 'Creation complete|Apply complete'
terraform_data.item[1]: Creation complete after 0s [id=0208273f-3d83-f587-b473-8a4151245360]
terraform_data.item[0]: Creation complete after 0s [id=314f737e-d68d-ea59-2716-fb4edd103841]
terraform_data.item[2]: Creation complete after 0s [id=b3c39a69-88d5-0180-9c7a-022b88eee134]
Apply complete! Resources: 3 added, 0 changed, 0 destroyed.
```

インスタンスは `terraform_data.item[0]` のように、番号つきのアドレスで指す。`terraform_data.item` だけで参照すると、全インスタンスのリストになる。`[*]`（スプラット式）を付けると、全インスタンスの属性を、リストにして取り出せる。

```console
$ echo 'terraform_data.item[1].output' | terraform console
"beta"
$ echo 'terraform_data.item[*].output' | terraform console
[
  "alpha",
  "beta",
  "gamma",
]
```

`count` では、インスタンスがリストの位置に結び付く。リストの先頭の要素を消すと、残りの要素の位置が、一つずつずれる。

```diff
 locals {
-  names = ["alpha", "beta", "gamma"]
+  names = ["beta", "gamma"]
 }
```

```console
$ terraform plan -no-color | grep -E '^  # |^Plan:'
  # terraform_data.item[0] will be updated in-place
  # terraform_data.item[1] will be updated in-place
  # terraform_data.item[2] will be destroyed
  # (because index [2] is out of range for count)
Plan: 0 to add, 2 to change, 1 to destroy.
```

消したのは `"alpha"` だけなのに、`item[0]` と `item[1]` の `input` が書き換わり、末尾の `item[2]` が削除される計画になった。`item[0]` は、`alpha` を表していた位置が `beta` に変わっただけと見なされる。書き換えがリソースの作り直しになる種類のものであれば、関係のない要素まで作り直しになる。

## `for_each`: 要素ごとに作る

`for_each` にはマップか、文字列の集合を渡す。インスタンスは、マップのキー、または集合の要素の文字列で区別する。式の中では `each.key` と `each.value` で、いま処理している要素を参照できる。集合のときは、`each.key` と `each.value` は同じ値になる。

```console
$ cd ..
$ mkdir by-for-each
$ cd by-for-each
```

```hcl
locals {
  names = toset(["alpha", "beta", "gamma"])
}

resource "terraform_data" "item" {
  for_each = local.names
  input    = each.value
}
```

インスタンスは `terraform_data.item["alpha"]` のように、キーつきのアドレスで指す。この設定は、`terraform init` と `terraform apply` で反映してから、`terraform console` で確かめる。

```console
$ echo 'terraform_data.item["beta"].output' | terraform console
"beta"
$ echo 'keys(terraform_data.item)' | terraform console
[
  "alpha",
  "beta",
  "gamma",
]
```

先頭の `"alpha"` を、同じように消してみる。

```diff
 locals {
-  names = toset(["alpha", "beta", "gamma"])
+  names = toset(["beta", "gamma"])
 }
```

```console
$ terraform plan -no-color | grep -E '^  # |^Plan:'
  # terraform_data.item["alpha"] will be destroyed
  # (because key ["alpha"] is not in for_each map)
Plan: 0 to add, 0 to change, 1 to destroy.
```

消した `"alpha"` のインスタンスだけが削除の対象になり、ほかのインスタンスには手が付かない。インスタンスが位置ではなくキーに結び付いているからである。

マップを渡すと、キーと値を、別々に使える。

```hcl
resource "local_file" "files" {
  for_each = {
    "a.txt" = "first"
    "b.txt" = "second"
  }

  filename = "${path.module}/${each.key}"
  content  = each.value
}
```

## 使い分け

要素が増えたり減ったりする可能性があるなら、`for_each` を使う。要素に名前（キー）があれば、並び順が変わったり、途中の要素が消えたりしても、残りの要素は影響を受けない。

`count` を使うのは、同じものを数だけ作るときと、リソースを作るかどうかを切り替えるときである。`count = 0` にするとリソースは作られず、`count = 1` にすると一つ作られる。

```hcl
resource "local_file" "debug" {
  count = var.debug ? 1 : 0

  filename = "${path.module}/debug.txt"
  content  = "debug mode\n"
}
```

一つのリソースに、`count` と `for_each` を同時には書けない。

## `for_each` に渡せる値

`for_each` に渡せるのは、マップか、文字列の集合である。リストは渡せない。リストを渡すと、エラーになる。

```console
$ cd ..
$ mkdir list-error
$ cd list-error
```

```hcl
resource "terraform_data" "item" {
  for_each = ["alpha", "beta"]
  input    = each.value
}
```

```console
$ terraform plan
╷
│ Error: Invalid for_each argument
│
│   on main.tf line 2, in resource "terraform_data" "item":
│    2:   for_each = ["alpha", "beta"]
│
│ The given "for_each" argument value is unsuitable: the "for_each" argument
│ must be a map, or set of strings, and you have provided a value of type
│ tuple.
╵
```

エラーは、渡された値が `tuple` 型だと指摘している。`toset()` でリストを集合に変換する。集合は要素の重複を取り除くので、リストの要素が重複しているとき、重複したものは一つにまとまる。

もう一つの条件は、`for_each` の値（キーの集合）が計画の時点で決まっていることである。`apply` のあとでしか決まらない値をキーにすると、インスタンスの数が決まらないので、エラーになる。このほか、機密の値や、機密の値から導いた値は、インスタンスのキーとして露出するおそれがあるので、`for_each` には使えない。

```hcl
resource "random_pet" "name" {
  count = 2
}

resource "terraform_data" "item" {
  for_each = toset(random_pet.name[*].id)
  input    = each.value
}
```

```console
$ terraform plan

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  + create

Terraform planned the following actions, but then encountered a problem:

  # random_pet.name[0] will be created
  + resource "random_pet" "name" {
      + id        = (known after apply)
      + length    = 2
      + separator = "-"
    }

  # random_pet.name[1] will be created
  + resource "random_pet" "name" {
      + id        = (known after apply)
      + length    = 2
      + separator = "-"
    }

Plan: 2 to add, 0 to change, 0 to destroy.
╷
│ Error: Invalid for_each argument
│
│   on main.tf line 6, in resource "terraform_data" "item":
│    6:   for_each = toset(random_pet.name[*].id)
│     ├────────────────
│     │ random_pet.name is tuple with 2 elements
│
│ The "for_each" set includes values derived from resource attributes that
│ cannot be determined until apply, and so Terraform cannot determine the full
│ set of keys that will identify the instances of this resource.
│
│ When working with unknown values in for_each, it's better to use a map value
│ where the keys are defined statically in your configuration and where only
│ the values contain apply-time results.
│
│ Alternatively, you could use the -target planning option to first apply only
│ the resources that the for_each value depends on, and then apply a second
│ time to fully converge.
╵
```

エラーが勧めているように、キーは設定の中で決まる値にして、作ったあとに決まる値はマップの値の側に置く。`for` 式（[「条件式、`for` 式、スプラット式、`dynamic` ブロック」](../expr/loops.md)）で、番号をキーにしたマップを作る。

```hcl
resource "random_pet" "name" {
  count = 2
}

resource "terraform_data" "item" {
  for_each = { for i, p in random_pet.name : "pet-${i}" => p.id }
  input    = each.value
}
```

```console
$ terraform plan -no-color | grep -E '^  # |^Plan:'
  # random_pet.name[0] will be created
  # random_pet.name[1] will be created
  # terraform_data.item["pet-0"] will be created
  # terraform_data.item["pet-1"] will be created
Plan: 4 to add, 0 to change, 0 to destroy.
```

キー（`"pet-0"`、`"pet-1"`）は、`count` から決まるので計画の時点で分かる。値の `p.id` は `apply` のあとに決まる。
