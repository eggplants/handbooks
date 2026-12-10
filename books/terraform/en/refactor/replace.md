# `-replace`: replace a resource

Sometimes the real thing is broken, or you want to create a resource again without changing the configuration. You do not have to rewrite something in the configuration each time to force a replacement. If you add `-replace=ADDRESS` to `plan` and `apply`, you get a plan that deletes that resource and creates it again.

![random_pet.a, which has -replace specified, is deleted and then replaced. b, which refers to a's id through triggers_replace, is replaced too, and d, which refers to it through input, is updated in place. c, which does not refer to a, is left as it is](../images/replace.svg)

## Specify a replacement

Let's see how the two resources that refer to it change when `random_pet.a` is replaced. `terraform_data.b` refers to the `id` of `random_pet.a` through `triggers_replace`, and `terraform_data.d` refers to it through `input`.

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

`random_pet.a` is marked `will be replaced, as requested`. `-/+` means delete and then create.

`terraform_data.b` became `must be replaced` even though we did not specify it. When `a` is replaced, its `id` changes (`known after apply`). `triggers_replace` is an attribute that demands replacement of the resource when its value changes, so `b` is replaced too.

`terraform_data.d` is not replaced. The value of `input` changes, but `input` is an attribute that can be updated in place when its value changes. Through references, the replacement spreads to other resources only when the attribute that refers to it is one that demands replacement. A resource that has `replace_triggered_by` is replaced when the resource it names is replaced, even if it refers to no attribute ([`lifecycle`: change how replacement and deletion behave](../resources/lifecycle.md)).

`-replace` can be added to both `plan` and `apply`. However, an `apply` that takes a plan file ignores `-replace` even if you add it (with neither an error nor a warning). Add it to the `plan` that creates the plan file. To replace several resources, write `-replace` several times.

## Specify an instance

Specify a resource made with `count` or `for_each` by the address of the instance. The address contains quotation marks, as in `["x"]`, so enclose the whole thing in quotes to keep the shell from interpreting it.

```console
$ terraform apply -auto-approve -replace='random_pet.c["x"]' -no-color | grep -E 'replaced|Destroying|Creating|Apply complete'
  # random_pet.c["x"] will be replaced, as requested
random_pet.c["x"]: Destroying... [id=united-husky]
random_pet.c["x"]: Creating...
Apply complete! Resources: 1 added, 0 changed, 1 destroyed.
```

`random_pet.c["y"]` is left as it is. Only the one we specified was replaced.

## An address that does not exist is not an error

As long as the address is written correctly, Terraform gives neither an error nor a warning even if no such resource exists. It simply makes a plan with nothing to replace.

```console
$ terraform plan -replace=random_pet.zzz -no-color | grep -E 'No changes|Plan:'
No changes. Your infrastructure matches the configuration.
```

It ends with `No changes` and exit code 0. When you build this into automation, check in the output of `plan` that the replacement you intended is in the plan.

An address that is itself written incorrectly (one that does not have the shape of a resource, such as `zzz`) is an error, `Invalid force-replace address`. When you name a `count` or `for_each` resource without a key, you get a warning, `Incompletely-matched force-replace resource instance`.

## It cannot be combined with other plan modes

`-replace` works only in a normal plan. Specifying it together with `-destroy` or `-refresh-only` is an error.

```console
$ terraform plan -destroy -replace=random_pet.a -no-color

Error: Unsupported plan mode

Forcing resource instance replacement (with -replace=...) is allowed only in
normal planning mode.
```

## Mark with `terraform taint`

`terraform taint` writes a mark into the state saying that a resource is "broken". A marked resource becomes a target for replacement in the next `plan`.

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

`is tainted, so must be replaced` is how a marked resource is displayed. You can remove the mark with `terraform untaint`.

```console
$ terraform untaint random_pet.a
Resource instance random_pet.a has been successfully untainted.
$ terraform plan -no-color | grep -E 'No changes|^Plan:'
No changes. Your infrastructure matches the configuration.
```

`taint` rewrites the state on the spot. If the state is shared, the replacement is carried out even when someone else runs `apply` after you set the mark. `-replace` leaves no mark in the state and takes effect only for that `plan` and `apply`. When you want the replacement to happen just once, at that time, use `-replace`.
