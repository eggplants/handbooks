# `terraform apply`: apply the plan

`terraform apply` builds a plan, gets your approval, applies it for real, and writes the result to the state file. `apply` and `destroy` are what actually create, change, or delete things. `terraform test`, covered in a later chapter, also creates and removes real things by default.

## Apply

We use the same `random_pet` and `local_file` configuration as on the previous pages.

```console
$ mkdir hello
$ cd hello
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

After `terraform init`, run `terraform apply`.

```console
$ terraform apply

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  + create

Terraform will perform the following actions:

  # local_file.greeting will be created
  + resource "local_file" "greeting" {
      + content              = (known after apply)
      + content_base64sha256 = (known after apply)
      + content_base64sha512 = (known after apply)
      + content_md5          = (known after apply)
      + content_sha1         = (known after apply)
      + content_sha256       = (known after apply)
      + content_sha512       = (known after apply)
      + directory_permission = "0777"
      + file_permission      = "0777"
      + filename             = "./greeting.txt"
      + id                   = (known after apply)
    }

  # random_pet.name will be created
  + resource "random_pet" "name" {
      + id        = (known after apply)
      + length    = 2
      + separator = "-"
    }

Plan: 2 to add, 0 to change, 0 to destroy.

Do you want to perform these actions?
  Terraform will perform the actions described above.
  Only 'yes' will be accepted to approve.

  Enter a value: yes

random_pet.name: Creating...
random_pet.name: Creation complete after 0s [id=sweet-whippet]
local_file.greeting: Creating...
local_file.greeting: Creation complete after 0s [id=791946fc4636bbae11d56a21918cd4d66fd10676]

Apply complete! Resources: 2 added, 0 changed, 0 destroyed.
```

`apply` first shows the same plan as `plan` and then asks for approval. Applying starts only if you type `yes`. Any other input cancels without changing anything.

During the apply, `Creating...` and `Creation complete` appear for each resource. `[id=...]` is the identifier the provider assigned to that resource. `random_pet.name` is created first and `local_file.greeting` after it. The order is fixed because `local_file.greeting` uses the value of `random_pet.name` ([References and dependencies](../resources/dependencies.md)). The last line, `Apply complete! Resources: 2 added, 0 changed, 0 destroyed.`, gives the counts of the result.

Let's look at what was actually created.

```console
$ cat greeting.txt
Hello, sweet-whippet!
$ ls
greeting.txt  main.tf  terraform.tfstate
```

In addition to `greeting.txt`, there is now `terraform.tfstate`. This is the state file. `terraform show` displays the contents of the state file in a form people can read.

```console
$ terraform show
# local_file.greeting:
resource "local_file" "greeting" {
    content              = <<-EOT
        Hello, sweet-whippet!
    EOT
...
    directory_permission = "0777"
    file_permission      = "0777"
    filename             = "./greeting.txt"
    id                   = "791946fc4636bbae11d56a21918cd4d66fd10676"
}

# random_pet.name:
resource "random_pet" "name" {
    id        = "sweet-whippet"
    length    = 2
    separator = "-"
}
```

## The result is the same however many times you run it

Run `terraform apply` once more.

```console
$ terraform apply
random_pet.name: Refreshing state... [id=sweet-whippet]
local_file.greeting: Refreshing state... [id=791946fc4636bbae11d56a21918cd4d66fd10676]

No changes. Your infrastructure matches the configuration.

Terraform has compared your real infrastructure against your configuration and
found no differences, so no changes are needed.

Apply complete! Resources: 0 added, 0 changed, 0 destroyed.
```

The record in the state file, the real thing, and the configuration all agree, so Terraform does nothing. The name from `random_pet.name` does not change either, because the name decided by the random value is recorded in the state file. This property, where running the same configuration any number of times leaves the result unchanged, is called idempotence.

## Change the configuration and apply

Change the sentence written to the file and apply.

```diff
 resource "local_file" "greeting" {
   filename = "${path.module}/greeting.txt"
-  content  = "Hello, ${random_pet.name.id}!\n"
+  content  = "Hi, ${random_pet.name.id}!\n"
 }
```

```console
$ terraform apply
random_pet.name: Refreshing state... [id=sweet-whippet]
local_file.greeting: Refreshing state... [id=791946fc4636bbae11d56a21918cd4d66fd10676]

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
-/+ destroy and then create replacement

Terraform will perform the following actions:

  # local_file.greeting must be replaced
-/+ resource "local_file" "greeting" {
      ~ content              = <<-EOT # forces replacement
          - Hello, sweet-whippet!
          + Hi, sweet-whippet!
        EOT
      ~ content_base64sha256 = "c89XctOcksPQNYoi8uiKVnWBZ/jyUzARINPi3YXRlN4=" -> (known after apply)
      ~ content_base64sha512 = "/um4KOLpmPlo3Z2n2y0V4/1AKQudRz1um/cUsw9izYBPAexDjXh8EfBgAHoCfQk4szTp2qoQGN2PYUTShwtAIA==" -> (known after apply)
      ~ content_md5          = "543689d9cf7b0a60b1aaf2c39fa87b4d" -> (known after apply)
      ~ content_sha1         = "791946fc4636bbae11d56a21918cd4d66fd10676" -> (known after apply)
      ~ content_sha256       = "73cf5772d39c92c3d0358a22f2e88a56758167f8f253301120d3e2dd85d194de" -> (known after apply)
      ~ content_sha512       = "fee9b828e2e998f968dd9da7db2d15e3fd40290b9d473d6e9bf714b30f62cd804f01ec438d787c11f060007a027d0938b334e9daaa1018dd8f6144d2870b4020" -> (known after apply)
      ~ id                   = "791946fc4636bbae11d56a21918cd4d66fd10676" -> (known after apply)
        # (3 unchanged attributes hidden)
    }

Plan: 1 to add, 0 to change, 1 to destroy.

Do you want to perform these actions?
  Terraform will perform the actions described above.
  Only 'yes' will be accepted to approve.

  Enter a value: yes

local_file.greeting: Destroying... [id=791946fc4636bbae11d56a21918cd4d66fd10676]
local_file.greeting: Destruction complete after 0s
local_file.greeting: Creating...
local_file.greeting: Creation complete after 0s [id=7fbba5fb3523e8f6c1bbb4516517f2d3856ebb78]

Apply complete! Resources: 1 added, 0 changed, 1 destroyed.
```

Only `local_file.greeting` is replaced, and `random_pet.name` is left alone. `Destroying...` and `Destruction complete` are followed by `Creating...` and `Creation complete` because a change to `content` requires a replacement. The `Apply complete!` line counts `1 added, 0 changed, 1 destroyed`.

## Skip the confirmation

With `-auto-approve`, Terraform applies without asking for approval.

```console
$ terraform apply -auto-approve
random_pet.name: Refreshing state... [id=sweet-whippet]
local_file.greeting: Refreshing state... [id=7fbba5fb3523e8f6c1bbb4516517f2d3856ebb78]

No changes. Your infrastructure matches the configuration.

Terraform has compared your real infrastructure against your configuration and
found no differences, so no changes are needed.

Apply complete! Resources: 0 added, 0 changed, 0 destroyed.
```

If there are no differences, nothing happens. If there are, Terraform shows the plan and then starts applying without confirmation. It is convenient when you are trying things interactively, but it throws away the chance to read the plan. For automation, it is safer to save a plan beforehand and pass that plan to `apply` ([`-out`: save a plan and apply it](../run/plan-file.md)).

## When it fails partway

`apply` does not treat the whole run as one unit that can be rolled back. It applies resource by resource, following the dependencies (resources with no dependency between them are applied at the same time), so if it fails partway, what was created up to that point is not undone and stays. To see how a failure looks, let's create a `broken` directory, run `terraform init` in it, and make it create a file in the `locked` directory inside it, which it cannot write to.

```console
$ cd ..
$ mkdir broken
$ cd broken
$ mkdir locked
$ chmod 555 locked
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
  filename = "${path.module}/locked/greeting.txt"
  content  = "Hello, ${random_pet.name.id}!\n"
}
```

```console
$ terraform apply -auto-approve

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  + create

Terraform will perform the following actions:

  # local_file.greeting will be created
  + resource "local_file" "greeting" {
      + content              = (known after apply)
      + content_base64sha256 = (known after apply)
      + content_base64sha512 = (known after apply)
      + content_md5          = (known after apply)
      + content_sha1         = (known after apply)
      + content_sha256       = (known after apply)
      + content_sha512       = (known after apply)
      + directory_permission = "0777"
      + file_permission      = "0777"
      + filename             = "./locked/greeting.txt"
      + id                   = (known after apply)
    }

  # random_pet.name will be created
  + resource "random_pet" "name" {
      + id        = (known after apply)
      + length    = 2
      + separator = "-"
    }

Plan: 2 to add, 0 to change, 0 to destroy.
random_pet.name: Creating...
random_pet.name: Creation complete after 0s [id=super-caiman]
local_file.greeting: Creating...
╷
│ Error: Create local file error
│
│   with local_file.greeting,
│   on main.tf line 18, in resource "local_file" "greeting":
│   18: resource "local_file" "greeting" {
│
│ An unexpected error occurred while writing the file
│
│ +Original Error: open ./locked/greeting.txt: permission denied
╵
```

`random_pet.name` was created, and `local_file.greeting` failed. The error shows the cause (no permission to write) and where the failed resource is. What could be created is recorded in the state file.

```console
$ terraform state list
random_pet.name
```

`terraform state list` shows the list of resources recorded in the state file. The failed `local_file.greeting` is not in it. Remove the cause and run `apply` again, and only the remaining work is done. This holds, however, when the resource could not be created. A resource that fails after it was created (for example, because of a provisioner failure) stays in the state marked `tainted`, and the next `apply` destroys it and creates it again.

```console
$ chmod 755 locked
$ terraform apply -auto-approve
random_pet.name: Refreshing state... [id=super-caiman]

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  + create

Terraform will perform the following actions:

  # local_file.greeting will be created
  + resource "local_file" "greeting" {
      + content              = <<-EOT
            Hello, super-caiman!
        EOT
      + content_base64sha256 = (known after apply)
      + content_base64sha512 = (known after apply)
      + content_md5          = (known after apply)
      + content_sha1         = (known after apply)
      + content_sha256       = (known after apply)
      + content_sha512       = (known after apply)
      + directory_permission = "0777"
      + file_permission      = "0777"
      + filename             = "./locked/greeting.txt"
      + id                   = (known after apply)
    }

Plan: 1 to add, 0 to change, 0 to destroy.
local_file.greeting: Creating...
local_file.greeting: Creation complete after 0s [id=04f4a0d528cd5e1a6a4f8dd18b81fcfaebe08b74]

Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
```

`random_pet.name` already exists, so it stays as it is. Only `local_file.greeting` is counted in `Resources: 1 added`.

## Main options

The options about plans (`-var`, `-replace`, `-target`, `-refresh-only`, and so on) are collected in [`terraform plan`: preview the changes](plan.md). `apply` also has the following options.

| Option | What it does |
|---|---|
| `PLANFILE` (argument) | Applies a saved plan without confirmation |
| `-auto-approve` | Skips typing the approval |
| `-destroy` | Deletes everything that is managed (the same as `terraform destroy`) |
| `-refresh-only` | Updates only the record in the state to match the real thing. Does not change the real thing |
| `-backup=PATH` | Where to put a backup of the state file from before the apply |
| `-input=false` | Does not ask for input such as variable values. The approval question remains, so use `-auto-approve` or a saved plan to skip it |
| `-compact-warnings` | Shows only a summary of warnings when there are no errors |
| `-lock=false`, `-lock-timeout=DURATION` | Does not take the state lock, or keeps trying to take it for up to the given time |
| `-parallelism=N` | The number of operations to apply at the same time. The default is 10 |
