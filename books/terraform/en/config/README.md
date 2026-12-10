# Configuration file structure

Terraform configuration is written in `*.tf` files in HCL (HashiCorp Configuration Language).

## The files in a working directory form one configuration

All the `*.tf` files in the working directory are read and form one configuration. You can split them into any number of files and write anything in them. The order has no meaning either. You can refer to something written in another file, and also to something written later in the same file. File names are up to you, with two exceptions. `override.tf` and `*_override.tf` are treated separately, as files that override the configuration in other files, and files whose names start with `.` or end with `~` are not read ([Files in the working directory](../appendix/files.md)).

The following configuration is split into two files. `main.tf` refers to the `random_pet` written in `pet.tf`, and the reference is even written first.

```console
$ mkdir split
$ cd split
```

```hcl
resource "local_file" "greeting" {
  filename = "${path.module}/greeting.txt"
  content  = "Hello, ${random_pet.name.id}!\n"
}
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
```

```console
$ terraform plan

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

───────────────────────────────────────────────────────────────────────────────

Note: You didn't use the -out option to save this plan, so Terraform can't
guarantee to take exactly these actions if you run "terraform apply" now.
```

Both `local_file.greeting` and `random_pet.name` appear in the plan.

There is no rule for how to split files. These are common ways.

| File | What goes in it |
|---|---|
| `main.tf` | The center of the configuration, such as resources and data sources |
| `variables.tf` | `variable` blocks |
| `outputs.tf` | `output` blocks |
| `providers.tf`, `versions.tf` | The `terraform` block (version requirements) and `provider` blocks |

For a small configuration, a single `main.tf` is enough. As it grows, split it by role or by the group of things it manages. Files in subdirectories are not read (except the `tests/` directory, which `terraform test` reads). To use something placed in a subdirectory, call it as a module ([Modules](../modules/README.md)).

## Kinds of files

The files Terraform reads in a working directory are determined by their extensions.

| Extension | Contents |
|---|---|
| `.tf` | Configuration written in HCL |
| `.tf.json` | Configuration written in JSON. It means the same as HCL |
| `.tfvars`, `.tfvars.json` | Variable values. Only `terraform.tfvars`, `*.auto.tfvars`, and their `.json` forms are read automatically; pass the others with `-var-file` ([Passing variable values and their precedence](../values/passing.md)) |
| `.tftest.hcl`, `.tftest.json` | Tests for `terraform test` ([`terraform test`: test a configuration](../test/README.md)) |
| `.tfquery.hcl`, `.tfquery.json` | The searches that `terraform query` runs (not covered in this book) |
| `.tfmigrate.hcl` | State migration (not covered in this book) |
| `.terraform.lock.hcl` | The record of provider versions |

## Kinds of blocks

The contents of a configuration are a sequence of blocks. These are the blocks you can place at the top level.

| Block | Role | Chapter |
|---|---|---|
| `terraform` | Settings for Terraform itself (required versions, providers, backend) | [Providers](../providers/README.md), [State](../state/README.md) |
| `provider` | Provider settings | [Providers](../providers/README.md) |
| `resource` | Declares something to manage | [Resources and data sources](../resources/README.md) |
| `data` | Reads existing information | [Resources and data sources](../resources/README.md) |
| `ephemeral` | A value that exists only while planning and applying (an ephemeral resource) | [Handling sensitive information](../secrets/README.md) |
| `variable`, `locals`, `output` | Input, a named expression, and output | [Variables and outputs](../values/README.md) |
| `module` | Calls another configuration as a component | [Modules](../modules/README.md) |
| `moved`, `import`, `removed` | Restructuring state | [Restructuring state](../refactor/README.md) |
| `check` | Verifies conditions outside the configuration | [`precondition` / `postcondition` / `check`: verify assumptions and results](../resources/conditions.md) |
| `action` | An operation run outside of resources | [`action`: actions and provisioners](../actions/README.md) |

The next page looks at how to write blocks and arguments.
