# `moved`: 名前を変える

`moved` ブロックは「このアドレスのリソースは、あのアドレスに移った」と、Terraform に伝える。`apply` のとき、Terraform は実物を作り直さずに、状態の中のアドレスだけを付け替える。

![moved ブロックで、状態の中のアドレスを、古い名前から新しい名前に付け替える。実物は、そのまま残る](../images/moved.svg)

## リソースの名前を変える

まず、`random_pet.old` を作る。

```console
$ mkdir moved-demo
$ cd moved-demo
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

resource "random_pet" "old" {
  length = 2
}

output "pet" {
  value = random_pet.old.id
}
```

```console
$ terraform apply -auto-approve -no-color | sed -n '/^Outputs:/,$p'
Outputs:

pet = "sterling-cheetah"
```

リソースの名前を `name` に変える。`moved` ブロックを、同じ設定に足す。`from` は古いアドレス、`to` は新しいアドレスである。

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
  }
}

resource "random_pet" "name" {
  length = 2
}

moved {
  from = random_pet.old
  to   = random_pet.name
}

output "pet" {
  value = random_pet.name.id
}
```

```console
$ terraform plan -no-color | sed -n '/Terraform will perform/,/^Plan:/p'
Terraform will perform the following actions:

  # random_pet.old has moved to random_pet.name
    resource "random_pet" "name" {
        id        = "sterling-cheetah"
        # (2 unchanged attributes hidden)
    }

Plan: 0 to add, 0 to change, 0 to destroy.
```

`random_pet.old has moved to random_pet.name` が、組み替えの表示である。`Plan: 0 to add, 0 to change, 0 to destroy.` は、実物に、何も起きないことを示している。反映する。

```console
$ terraform apply -auto-approve -no-color | grep -E 'moved|Apply complete'
  # random_pet.old has moved to random_pet.name
Apply complete! Resources: 0 added, 0 changed, 0 destroyed.
$ terraform output pet
"sterling-cheetah"
```

出力値が反映の前と同じである。リソースは作り直されずに、名前だけが変わった。

`moved` ブロックは反映したあとも、設定に残しておく。あとから、古い状態を持つ環境（ほかの開発者や、別のワークスペース）が、この設定を使っても、同じ組み替えが行われる。設定を共有するすべての環境が、反映を終えたことが分かったら、消してもよい。モジュールとして配布している設定では、利用者の状態に古い名前が残っているかもしれないので、残し続ける。

## モジュールに移す

リソースを、モジュールの中に入れるときも、`moved` で、新しいアドレスを伝える。モジュールの中のリソースのアドレスは、`module.<呼び出しの名前>.<リソースのアドレス>` である。

```console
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

resource "random_pet" "name" {
  length = 2
}

output "id" {
  value = random_pet.name.id
}
```

```hcl
module "pets" {
  source = "./modules/pets"
}

moved {
  from = random_pet.name
  to   = module.pets.random_pet.name
}

output "pet" {
  value = module.pets.id
}
```

```console
$ terraform init -no-color | grep -A1 'Initializing modules'
Initializing modules...
- pets in modules/pets
$ terraform plan -no-color | sed -n '/Terraform will perform/,/^Plan:/p'
Terraform will perform the following actions:

  # random_pet.name has moved to module.pets.random_pet.name
    resource "random_pet" "name" {
        id        = "sterling-cheetah"
        # (2 unchanged attributes hidden)
    }

Plan: 0 to add, 0 to change, 0 to destroy.
```

実物は変わらない計画である。反映して、出力値が同じであることを確かめる。

```console
$ terraform apply -auto-approve -no-color | grep -E 'Apply complete'
Apply complete! Resources: 0 added, 0 changed, 0 destroyed.
$ terraform state list
module.pets.random_pet.name
$ terraform output pet
"sterling-cheetah"
```

## `count` から `for_each` に変える

`count` で作ったインスタンスは番号 `[0]` で区別される。`for_each` に変えると、キー `["a"]` で区別される。インスタンスごとに、`moved` で対応づける。

```console
$ cd ..
$ mkdir moved-count
$ cd moved-count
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
  count  = 2
  length = 2
}
```

```console
$ terraform state list
random_pet.p[0]
random_pet.p[1]
```

`for_each` に変えて、`moved` を足す。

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
  length   = 2
}

moved {
  from = random_pet.p[0]
  to   = random_pet.p["a"]
}

moved {
  from = random_pet.p[1]
  to   = random_pet.p["b"]
}
```

```console
$ terraform plan -no-color | grep -E 'moved|^Plan:'
  # random_pet.p[0] has moved to random_pet.p["a"]
  # random_pet.p[1] has moved to random_pet.p["b"]
Plan: 0 to add, 0 to change, 0 to destroy.
```

## リソースの種類を変える

プロバイダーが対応していれば、`moved` で、リソースの種類を変えることもできる。`null` プロバイダーの `null_resource` は `terraform_data` に置き換えられた。`terraform_data` は、`null_resource` からの移行に対応している。

```console
$ cd ..
$ mkdir moved-type
$ cd moved-type
```

```hcl
terraform {
  required_providers {
    null = {
      source  = "hashicorp/null"
      version = "~> 3.3"
    }
  }
}

resource "null_resource" "x" {
  triggers = {
    v = "1"
  }
}
```

```hcl
resource "terraform_data" "x" {
  triggers_replace = {
    v = "1"
  }
}

moved {
  from = null_resource.x
  to   = terraform_data.x
}
```

```console
$ terraform init -no-color | grep -E 'terraform.io/builtin'
- terraform.io/builtin/terraform is built in to Terraform
$ terraform plan -no-color | sed -n '/Terraform will perform/,/^Plan:/p'
Terraform will perform the following actions:

  # null_resource.x has moved to terraform_data.x
    resource "terraform_data" "x" {
        id               = "4559785683680403523"
        # (1 unchanged attribute hidden)
    }

Plan: 0 to add, 0 to change, 0 to destroy.
```

種類を変える `moved` は、移行先のリソースが移行に対応しているときだけ使える。対応していない種類の間（たとえば `random_pet` から `random_integer`）で書くと、`plan` が `Unable to Move Resource State` というエラーで止まる。
