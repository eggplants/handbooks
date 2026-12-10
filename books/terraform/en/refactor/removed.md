# `removed`: stop managing a resource

If you delete a `resource` block from the configuration, Terraform tries to delete that resource. The `removed` block is for when you want to stop Terraform's management but leave the real thing in place.

First, create two resources.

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

## Deleting just the block deletes the resource

Delete the block for `random_pet.b` from the configuration.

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

The state has `random_pet.b`, but the configuration does not. Terraform treats this as a "resource that is no longer needed" and plans to delete it.

## Keep the real thing with `lifecycle { destroy = false }`

In `from` of the `removed` block, write the address of the resource to stop managing. `destroy = false` in the `lifecycle` block is the setting that keeps the real thing from being deleted.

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

`will no longer be managed by Terraform, but will not be destroyed` is how stopping management is displayed. As `Plan: 0 to add, 0 to change, 0 to destroy.` says, nothing happens to the real thing. The warning tells you that only the record in the state is discarded and the real thing is not deleted. When you apply, `random_pet.b` disappears from the state.

```console
$ terraform apply -auto-approve -no-color | grep -E 'Apply complete'
Apply complete! Resources: 0 added, 0 changed, 0 destroyed.
$ terraform state list
random_pet.a
```

If you do not write a `lifecycle` block (or you write `destroy = true`), the real thing is deleted even though you wrote a `removed` block. The default of `destroy` is `true`.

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

Even in a configuration where you deleted the `resource` block and left only the `removed` block, without `destroy = false` the plan is the same deletion as when you simply deleted the block.

## It cannot coexist with a block at the same address

If a `resource` block with the same address as the `from` of a `removed` block remains in the configuration, it is an error.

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

A `removed` block is a declaration that "this resource has been removed from the configuration", so write it after you delete the `resource` block.

## Remove a whole module

`from` can also hold the address of a module call. All the resources inside the module come out of management.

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

Delete the `module "pets"` block and write a `removed` block in its place.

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

## Remove just one instance

You cannot attach an instance key (`["b"]` or `[1]`) to the `from` of a `removed` block. When you want to take only one of the instances made with `for_each` or `count` out of management, you cannot use a `removed` block.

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

In this case, use `terraform state rm`. Take `"b"` out of the `for_each` set, and then remove only the `"b"` instance on the state side.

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

`state rm` rewrites the state on the spot. With local state, the state from before the rewrite is saved in a file named `terraform.tfstate.<UNIX time>.backup`. No plan is shown, so check the address with `terraform state list` before you run it. With `-dry-run`, it shows only what would be removed, without rewriting the state.
