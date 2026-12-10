# `precondition` / `postcondition` / `check`: verify assumptions and results

You can write into the configuration what the configuration assumes and what the applied result must satisfy, and check it each time you run `plan` or `apply`. There are three ways to check.

| How you write it | Where it goes | When it fails |
|---|---|---|
| `precondition` | `lifecycle` block, `output` block | Raises an error and stops |
| `postcondition` | `lifecycle` block | Raises an error and stops |
| `check` | Top level | Only shows a warning and does not stop |

During `terraform plan -refresh-only`, a failure of `precondition` and `postcondition` is a warning, not an error.

## `precondition`: check before creating

`precondition` is evaluated before a resource is created or updated. It is evaluated on every `plan` and `apply`, even when nothing changes. If the `condition` does not become `true`, Terraform stops with the `error_message` as the error. Use it to check whether the values of other resources satisfy the assumptions of this resource.

```console
$ mkdir conditions
$ cd conditions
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

  lifecycle {
    precondition {
      condition     = random_pet.name.length >= 3
      error_message = "The name needs at least 3 words."
    }
  }
}
```

```console
$ terraform plan

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  + create

Terraform planned the following actions, but then encountered a problem:

  # random_pet.name will be created
  + resource "random_pet" "name" {
      + id        = (known after apply)
      + length    = 2
      + separator = "-"
    }

Plan: 1 to add, 0 to change, 0 to destroy.
╷
│ Error: Resource precondition failed
│
│   on main.tf line 24, in resource "local_file" "greeting":
│   24:       condition     = random_pet.name.length >= 3
│     ├────────────────
│     │ random_pet.name.length is 2
│
│ The name needs at least 3 words.
╵
```

The error shows the location of the failed condition, the values used in the condition expression (`random_pet.name.length is 2`), and the `error_message` you wrote. If the values are decided at the time of the plan, it fails at `plan`. A condition that uses values decided after creation is evaluated partway through `apply` and fails there.

## `postcondition`: check after creating

`postcondition` is evaluated after a resource or data source has been created or read. At the plan stage too, it is evaluated when the values are already known, and if it fails there, the plan stops with an error. In the condition expression, `self` refers to the resource's own attributes. It also works in `data` blocks.

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.9"
    }
  }
}

data "local_file" "motd" {
  filename = "${path.module}/motd.txt"

  lifecycle {
    postcondition {
      condition     = length(self.content) > 0
      error_message = "motd.txt is empty."
    }
  }
}
```

Make it read an empty `motd.txt`.

```console
$ ls -l motd.txt
-rw-r--r-- 1 alice alice 0 Dec  9 21:15 motd.txt
$ terraform plan
data.local_file.motd: Reading...
data.local_file.motd: Read complete after 0s [id=da39a3ee5e6b4b0d3255bfef95601890afd80709]

Planning failed. Terraform encountered an error while generating this plan.

╷
│ Error: Resource postcondition failed
│
│   on main.tf line 15, in data "local_file" "motd":
│   15:       condition     = length(self.content) > 0
│     ├────────────────
│     │ self.content is ""
│
│ motd.txt is empty.
╵
```

The contents of a data source are not known until it has been read. A condition after reading lets you check whether the contents are what you expected.

## `check`: notify with a warning

A `check` block verifies conditions outside the configuration, independently of resources. Even when the condition fails, it only shows a warning, and neither `plan` nor `apply` stops. Use it to learn, after applying, whether the environment is in the right state.

Inside a `check` block you write an `assert` block. If the `assert` condition does not hold, the `error_message` becomes a warning. You can also write a data source that is usable only inside a `check` block. Even if a data source that examines an external state fails, inside a `check` it ends with a warning.

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.9"
    }
  }
}

resource "terraform_data" "app" {
  input = "app"
}

check "motd_not_empty" {
  data "local_file" "motd" {
    filename = "${path.module}/motd.txt"
  }

  assert {
    condition     = length(data.local_file.motd.content) > 0
    error_message = "motd.txt is empty."
  }
}
```

```console
$ terraform apply -auto-approve
data.local_file.motd: Reading...
data.local_file.motd: Read complete after 0s [id=da39a3ee5e6b4b0d3255bfef95601890afd80709]

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  + create
 <= read (data resources)

Terraform will perform the following actions:

  # data.local_file.motd will be read during apply
  # (config will be reloaded to verify a check block)
 <= data "local_file" "motd" {
      + content_base64sha256 = "47DEQpj8HBSa+/TImW+5JCeuQeRkm5NMpJWZG3hSuFU="
      + content_base64sha512 = "z4PhNX7vuL3xVChQ1m2AB9Yg5AULVxXcg/SpIdNs6c5H0NE8XYXysP+DGNKHfuwvY7kxvUdBeoGlODJ6+SfaPg=="
      + content_md5          = "d41d8cd98f00b204e9800998ecf8427e"
      + content_sha1         = "da39a3ee5e6b4b0d3255bfef95601890afd80709"
      + content_sha256       = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
      + content_sha512       = "cf83e1357eefb8bdf1542850d66d8007d620e4050b5715dc83f4a921d36ce9ce47d0d13c5d85f2b0ff8318d2877eec2f63b931bd47417a81a538327af927da3e"
      + filename             = "./motd.txt"
      + id                   = "da39a3ee5e6b4b0d3255bfef95601890afd80709"
        # (2 unchanged attributes hidden)
    }

  # terraform_data.app will be created
  + resource "terraform_data" "app" {
      + id     = (known after apply)
      + input  = "app"
      + output = (known after apply)
    }

Plan: 1 to add, 0 to change, 0 to destroy.
terraform_data.app: Creating...
terraform_data.app: Creation complete after 0s [id=3f19a060-f48e-95fc-835e-8323d7bb1c0b]
data.local_file.motd: Reading...
data.local_file.motd: Read complete after 0s [id=da39a3ee5e6b4b0d3255bfef95601890afd80709]
╷
│ Warning: Check block assertion failed
│
│   on main.tf line 20, in check "motd_not_empty":
│   20:     condition     = length(data.local_file.motd.content) > 0
│     ├────────────────
│     │ data.local_file.motd.content is ""
│
│ motd.txt is empty.
╵

Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
```

A warning appeared, but `terraform_data.app` was created and the run ended with `Apply complete!`. In the warning you can see the name of the `check` (`motd_not_empty`) and the `error_message`.

## Choosing between them

- If it is an assumption for creating the resource, use `precondition`. If it fails, you want to stop without creating.
- If it is a result after the resource has been created, use `postcondition`. If the result is bad, you want to stop without creating the resources that follow.
- If it is a check on the health of the environment, unrelated to any resource, use `check`. You only want to be told the result and do not want to stop the apply.

Checking the value of an input variable is the job of `validation` in the `variable` block ([`validation` / `sensitive` / `nullable`: set conditions on input](../values/validation.md)).
