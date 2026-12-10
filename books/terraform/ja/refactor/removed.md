# `removed`: 管理をやめる

設定から `resource` ブロックを消すと、Terraform は、そのリソースを削除しようとする。実物を残したまま、Terraform の管理だけをやめたいときに使うのが、`removed` ブロックである。

まず、二つのリソースを作る。

```console
$ mkdir removed-demo
$ cd removed-demo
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

resource "random_pet" "b" {}
```

```console
$ terraform state list
random_pet.a
random_pet.b
```

## ブロックを消すだけでは削除される

`random_pet.b` のブロックを、設定から消す。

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
```

```console
$ terraform plan -no-color | sed -n '/Terraform will perform/,/^Plan:/p'
Terraform will perform the following actions:

  # random_pet.b will be destroyed
  # (because random_pet.b is not in configuration)
  - resource "random_pet" "b" {
      - id        = "fun-mudfish" -> null
      - length    = 2 -> null
      - separator = "-" -> null
    }

Plan: 0 to add, 0 to change, 1 to destroy.
```

状態には `random_pet.b` があるのに、設定には無い。Terraform はこれを「不要になったリソース」として、削除する計画を立てる。

## `lifecycle { destroy = false }` で実物を残す

`removed` ブロックの `from` に、管理をやめるリソースのアドレスを書く。`lifecycle` ブロックの `destroy = false` が実物を削除しない指定である。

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

removed {
  from = random_pet.b

  lifecycle {
    destroy = false
  }
}
```

```console
$ terraform plan -no-color | grep -E '^ +# |^Plan:|Warning'
 # random_pet.b will no longer be managed by Terraform, but will not be destroyed
 # (destroy = false is set in the configuration)
        # (2 unchanged attributes hidden)
Plan: 0 to add, 0 to change, 0 to destroy.
Warning: Some objects will no longer be managed by Terraform
```

`will no longer be managed by Terraform, but will not be destroyed` が、管理をやめる表示である。`Plan: 0 to add, 0 to change, 0 to destroy.` のとおり、実物には何もしない。警告は状態の記録だけを捨てて、実物は削除しないことを知らせている。反映すると、状態から `random_pet.b` が消える。

```console
$ terraform apply -auto-approve -no-color | grep -E 'Apply complete'
Apply complete! Resources: 0 added, 0 changed, 0 destroyed.
$ terraform state list
random_pet.a
```

`lifecycle` ブロックを書かない（あるいは `destroy = true` と書く）と、`removed` ブロックを書いても、実物は削除される。`destroy` の既定値は `true` である。

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
  }
}

removed {
  from = random_pet.a
}
```

```console
$ terraform plan -no-color | sed -n '/Terraform will perform/,/^Plan:/p'
Terraform will perform the following actions:

  # random_pet.a will be destroyed
  # (because random_pet.a is not in configuration)
  - resource "random_pet" "a" {
      - id        = "simple-kiwi" -> null
      - length    = 2 -> null
      - separator = "-" -> null
    }

Plan: 0 to add, 0 to change, 1 to destroy.
```

`resource` ブロックを消して `removed` ブロックだけを残した設定でも、`destroy = false` がなければ、計画はブロックを消しただけの場合と同じ削除である。

## 同じアドレスのブロックと並べられない

`removed` ブロックの `from` と同じアドレスの `resource` ブロックが、設定に残っていると、エラーになる。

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

removed {
  from = random_pet.a

  lifecycle {
    destroy = false
  }
}
```

```console
$ terraform plan -no-color

Error: Removed resource still exists

  on main.tf line 10:
  10: resource "random_pet" "a" {}

This statement declares that random_pet.a was removed, but it is still declared
in configuration.
```

`removed` ブロックは「このリソースは、設定から取り除いた」という宣言なので、`resource` ブロックを消してから、書く。

## モジュールをまるごと外す

`from` にはモジュールの呼び出しのアドレスも書ける。モジュールの中のリソースがすべて管理から外れる。

```console
$ cd ..
$ mkdir removed-module
$ cd removed-module
$ mkdir -p modules/pets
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

resource "random_pet" "name" {}
```

```hcl
module "pets" {
  source = "./modules/pets"
}
```

`module "pets"` のブロックを消して、代わりに `removed` ブロックを書く。

```hcl
removed {
  from = module.pets

  lifecycle {
    destroy = false
  }
}
```

```console
$ terraform plan -no-color | sed -n '/Terraform will perform/,/^Plan:/p'
Terraform will perform the following actions:

 # module.pets.random_pet.name will no longer be managed by Terraform, but will not be destroyed
 # (destroy = false is set in the configuration)
 . resource "random_pet" "name" {
        id        = "clever-seasnail"
        # (2 unchanged attributes hidden)
    }

Plan: 0 to add, 0 to change, 0 to destroy.
```

## インスタンス一つだけを外す

`removed` ブロックの `from` にはインスタンスのキー（`["b"]` や `[1]`）を付けられない。`for_each` や `count` で作ったインスタンスのうち、一つだけを管理から外したいときは、`removed` ブロックが使えない。

```console
$ cd ..
$ mkdir removed-instance
$ cd removed-instance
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

resource "random_pet" "p" {
  for_each = toset(["a", "b"])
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

resource "random_pet" "p" {
  for_each = toset(["a"])
}

removed {
  from = random_pet.p["b"]

  lifecycle {
    destroy = false
  }
}
```

```console
$ terraform plan -no-color

Error: Resource instance keys not allowed

  on main.tf line 15, in removed:
  15:   from = random_pet.p["b"]

Resource address must be a resource (e.g. "test_instance.foo"), not a resource
instance (e.g. "test_instance.foo[1]").
```

この場合は、`terraform state rm` を使う。`for_each` の集合から `"b"` を外してから、状態の側で、`"b"` のインスタンスだけを取り除く。

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
  }
}

resource "random_pet" "p" {
  for_each = toset(["a"])
}
```

```console
$ terraform state rm 'random_pet.p["b"]'
Removed random_pet.p["b"]
Successfully removed 1 resource instance(s).
$ terraform state list
random_pet.p["a"]
$ terraform plan -no-color | grep -E 'No changes|^Plan:'
No changes. Your infrastructure matches the configuration.
```

`state rm` は、実行したその場で、状態を書き換える。ローカルの状態では、書き換える前の状態が `terraform.tfstate.<UNIX 時刻>.backup` というファイルに、保存される。計画は表示されないので、実行する前に、アドレスを `terraform state list` で確かめる。`-dry-run` を付けると、状態を書き換えずに、外すものだけを表示する。
