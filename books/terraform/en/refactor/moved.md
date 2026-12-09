# `moved`: rename a resource

A `moved` block tells Terraform that "the resource at this address has moved to that address". At `apply`, Terraform changes only the address inside the state, without recreating the real thing.

![A moved block changes the address in the state from the old name to the new name. The real resource stays as it is](../images/moved.svg)

## Rename a resource

First, create `random_pet.old`.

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

Change the resource's name to `name`. Add a `moved` block to the same configuration. `from` is the old address and `to` is the new address.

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

`random_pet.old has moved to random_pet.name` is how the restructuring is displayed. `Plan: 0 to add, 0 to change, 0 to destroy.` shows that nothing happens to the real thing. Apply it.

```console
$ terraform apply -auto-approve -no-color | grep -E 'moved|Apply complete'
  # random_pet.old has moved to random_pet.name
Apply complete! Resources: 0 added, 0 changed, 0 destroyed.
$ terraform output pet
"sterling-cheetah"
```

The output value is the same as before applying. The resource was not recreated, and only its name changed.

Keep the `moved` block in the configuration even after you apply it. Then, if an environment that still has the old state (another developer or another workspace) uses this configuration later, the same restructuring takes place there. Once you know that every environment sharing the configuration has applied it, you may delete it. In a configuration that you distribute as a module, keep it for good, because users' state may still hold the old name.

## Move into a module

When you move a resource into a module, you also tell Terraform the new address with `moved`. The address of a resource inside a module is `module.<call name>.<resource address>`.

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

The plan leaves the real thing unchanged. Apply it and check that the output value is the same.

```console
$ terraform apply -auto-approve -no-color | grep -E 'Apply complete'
Apply complete! Resources: 0 added, 0 changed, 0 destroyed.
$ terraform state list
module.pets.random_pet.name
$ terraform output pet
"sterling-cheetah"
```

## Change from `count` to `for_each`

Instances made with `count` are told apart by index `[0]`. After you change to `for_each`, they are told apart by key `["a"]`. Map them one by one with `moved`.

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

Change to `for_each` and add `moved`.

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

## Change the type of a resource

If the provider supports it, `moved` can also change the type of a resource. `null_resource` of the `null` provider has been superseded by `terraform_data`, and `terraform_data` supports migration from `null_resource`.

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

A `moved` that changes the type can be used only when the destination resource supports migration. If you write one between types that do not (for example, from `random_pet` to `random_integer`), `plan` stops with an error called `Unable to Move Resource State`.
