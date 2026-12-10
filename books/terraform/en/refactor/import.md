# `import`: bring an existing resource under management

Sometimes you want to bring a resource that was created outside Terraform under Terraform's management: a server made by hand in a console, a network made by another tool, or a resource whose state was lost. For such resources, the real thing exists but the state has no record of it. An `import` block links the real thing to a resource in the configuration and records it in the state.

The arguments of an `import` block are as follows. Exactly one of `id` and `identity` is required.

| Argument | Meaning |
|---|---|
| `to` | The address of the resource to import into (required) |
| `id` | The identifier that points to the real thing to import |
| `identity` | Points to the real thing by its identity instead of `id` |
| `for_each` | Imports several real things from one block |
| `provider` | Selects the provider configuration to use for the import, by alias |

The form of `id` differs by resource type. For a server, it is that server's ID. What form it takes is written in the "Import" section of the resource in the provider's documentation.

To keep the examples in this book self-contained, we do not use real things in the outside world. Instead, we use resources whose state can be restored from the identifier string. For `time_static`, the identifier is a time string in RFC 3339 format. For `random_integer`, it is a string of the form `result,min,max`.

## Import with an `import` block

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

Write in the configuration a `resource` block that corresponds to the real thing you are importing. Make its arguments the same as the real thing's attributes.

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

`will be imported` is how the import is displayed. `Plan: 1 to import, 0 to add, 0 to change, 0 to destroy.` shows that it only imports and does nothing to the real thing. Apply it.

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

After the import, `plan` says `No changes`. The configuration and the real thing match.

## Check for differences between the real thing and the configuration

If the attributes of the real thing to import disagree with the configuration, the `plan` shows not only the import but also a difference to rewrite or replace. Fix the mismatch on the configuration side. If you `apply` without fixing it, the real thing is rewritten or replaced.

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

The maximum differs between the real thing being imported (`6`) and the configuration (`10`).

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

`# Warning: this will destroy the imported resource` and `forces replacement` appear. The plan replaces the real thing that was just imported, putting a new value in its place. What we want to import is the real thing as it is now, so we match the configuration to the real thing.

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

## Generate the configuration

When the real thing has many attributes, writing the `resource` block by hand is tedious. With `terraform plan -generate-config-out=FILE`, Terraform reads the real thing named in the `import` block and writes the `resource` block to a file. Only import targets that have no `resource` block in the configuration are written. The targets are limited to resources of the root module, and it cannot be used with an `import` block that uses `for_each` (write that `resource` block by hand). If the output file already exists, it stops with an error, `Target generated file already exists`.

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

The `resource` blocks for the import targets were written to `generated.tf`. As the warning says, this feature is experimental. Do not use the generated configuration as it is: check its contents and then move it into your real configuration files. Arguments whose value is `null`, such as `keepers = null` and `seed = null`, are written out too, so you can delete the lines you do not need.

```console
$ terraform apply -auto-approve -no-color | grep -E 'Apply complete'
Apply complete! Resources: 2 imported, 0 added, 0 changed, 0 destroyed.
$ terraform plan -no-color | grep -E 'No changes|^Plan:'
No changes. Your infrastructure matches the configuration.
```

## Import several resources

`for_each` works in an `import` block too. Use it to import several real things of the same type at once.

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

## The `terraform import` command

Before the `import` block existed, you imported with the command `terraform import ADDR ID`. The command rewrites the state on the spot. No plan is shown, and the result of the import does not appear in a review of the configuration. Today, use the `import` block.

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
