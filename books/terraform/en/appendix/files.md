# Files in the working directory

When you run Terraform, files other than configuration files appear in the working directory. Which ones do you write yourself, which ones does Terraform create, and which ones go into version control? We list them and create them to check.

## The list

The main files you write yourself are of the following four kinds. There are also `*.tfquery.hcl` and `*.tfmigrate.hcl` files, which this book does not cover.

| File | Contents | Version control |
|---|---|---|
| `*.tf`, `*.tf.json` | Configuration | Include |
| `override.tf`, `*_override.tf` | Overrides to the configuration | Depends |
| `terraform.tfvars`, `*.auto.tfvars` | Variable values | Depends |
| `*.tftest.hcl`, `tests/` | Tests | Include |

Include `.tfvars` files as long as they contain no sensitive information. We look at override files later, in "Override the configuration".

The files that Terraform creates are as follows. The only one that goes into version control is `.terraform.lock.hcl`; the others are excluded.

| File | Created by | Contents |
|---|---|---|
| `.terraform.lock.hcl` | `init` | The versions of the selected providers |
| `.terraform/` | `init` | Providers, modules, backend settings, the selected workspace |
| `terraform.tfstate` | `apply` | The state |
| `terraform.tfstate.backup` | `apply` | The previous state |
| `terraform.tfstate.UNIX_TIME.backup` | `state` commands | The state before it was rewritten |
| `terraform.tfstate.d/` | `workspace new` | The state for each workspace |
| `.terraform.tfstate.lock.info` | State locking | Information about the lock. It disappears when the operation finishes (it stays if the process is killed) |
| A plan file | `plan -out` | The saved plan. Its name is the one you passed to `-out` |

State files and plan files can contain sensitive information in plain text ([Handling sensitive information](../secrets/README.md)). `.terraform/` contains the values passed with `-backend-config` too.

## Create them for real

We make a small configuration, run the commands in order, and watch the files increase. The configuration uses a local module and one provider.

```console
$ mkdir -p files-demo/modules/pet files-demo/work
$ cd files-demo/work
```

```hcl
resource "random_pet" "this" {}

output "name" {
  value = random_pet.this.id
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

module "pet" {
  source = "../modules/pet"
}

resource "terraform_data" "app" {
  input = "v1"
}
```

What `terraform init` creates is `.terraform/` and `.terraform.lock.hcl`.

```console
$ terraform init -no-color > /dev/null
$ ls -A
.terraform  .terraform.lock.hcl  main.tf
$ ls -A .terraform
modules  providers
```

Inside `.terraform/` are the provider's executable and the list of modules in use.

```console
$ find .terraform/providers -type f
.terraform/providers/registry.terraform.io/hashicorp/random/3.9.1/linux_amd64/terraform-provider-random_v3.9.1_x5
.terraform/providers/registry.terraform.io/hashicorp/random/3.9.1/linux_amd64/LICENSE.txt
$ jq -c '.Modules[]' .terraform/modules/modules.json
{"Key":"","Source":"","Dir":"."}
{"Key":"pet","Source":"../modules/pet","Dir":"../modules/pet"}
```

`terraform apply` creates the state file. If you `apply` again and the state changes, the previous state is left as `.backup`.

```console
$ terraform apply -auto-approve -no-color > /dev/null
$ ls -A
.terraform  .terraform.lock.hcl  main.tf  terraform.tfstate
$ sed -i 's/v1/v2/' main.tf
$ terraform apply -auto-approve -no-color > /dev/null
$ ls -A
.terraform           main.tf            terraform.tfstate.backup
.terraform.lock.hcl  terraform.tfstate
```

The plan file, and the state from before a `terraform state` command rewrites it, also become files.

```console
$ terraform plan -out=tfplan -no-color > /dev/null
$ terraform state rm module.pet.random_pet.this
Removed module.pet.random_pet.this
Successfully removed 1 resource instance(s).
$ ls -A
.terraform           terraform.tfstate                    tfplan
.terraform.lock.hcl  terraform.tfstate.1796855333.backup
main.tf              terraform.tfstate.backup
```

The number that follows `terraform.tfstate.` is the time of the rewrite (UNIX time).

When you create a workspace, the places that hold state increase, and the name of the selected workspace goes into `.terraform/environment`.

```console
$ terraform workspace new dev -no-color > /dev/null
$ find terraform.tfstate.d
terraform.tfstate.d
terraform.tfstate.d/dev
$ cat .terraform/environment
dev
```

## Override the configuration

A file named `override.tf`, and files whose names end with `_override.tf`, override the configuration in other files. The `.tf.json` form works too. Override files are loaded after the other files have been read.

First, if you write the same resource again in an ordinary file, you get a duplicate error.

```console
$ cd ../..
$ mkdir override-demo
$ cd override-demo
```

```hcl
variable "size" {
  type    = number
  default = 1
}

resource "terraform_data" "app" {
  input = "from main.tf, size ${var.size}"
}
```

```hcl
resource "terraform_data" "app" {
  input = "from extra.tf"
}
```

```console
$ terraform validate -no-color 2>&1 | grep '^Error'
Error: Duplicate resource "terraform_data" configuration
```

If you write the same thing in `override.tf`, there is no error, and `input` is replaced.

```hcl
resource "terraform_data" "app" {
  input = "from override.tf"
}
```

```console
$ rm extra.tf
$ terraform plan -no-color | grep '+ input'
      + input  = "from override.tf"
```

You can write just part of a block and replace it, as with `default` in a `variable`. If there are several override files, they are applied in the dictionary order of their file names, and the later file wins.

```hcl
variable "size" {
  default = 7
}
```

```hcl
variable "size" {
  default = 5
}
```

```console
$ rm override.tf
$ terraform plan -no-color | grep '+ input'
      + input  = "from main.tf, size 5"
```

`size` became the `5` from `zz_override.tf`. If the block being overridden does not exist in another file, you get an error.

```hcl
resource "terraform_data" "nope" {
  input = "x"
}
```

```console
$ terraform validate -no-color 2>&1 | grep '^Error'
Error: Missing resource to override
```

With override files, you can no longer tell the actual value just by reading the original file. It is best to limit where you use them. If a file only swaps values on your own machine, do not put it in version control. If the team shares it, put it in.

Terraform also skips files whose names start with `.`, files whose names end with `~`, and files whose names are enclosed in `#`. This avoids the temporary and backup files that editors create.

```console
$ rm override.tf aa_override.tf zz_override.tf
$ printf 'variable "size" {\n  default = 9\n}\n' > override.tf~
$ printf 'variable "size" {\n  default = 9\n}\n' > .override.tf
$ terraform plan -no-color | grep '+ input'
      + input  = "from main.tf, size 1"
```

`size` stays at the `1` from `main.tf`.

## Exclude what should not go into version control

In `.gitignore`, write the files that Terraform creates that you do not want to include.

```text
.terraform/
*.tfstate
*.tfstate.*
tfplan
```

`*.tfstate.*` excludes `terraform.tfstate.backup`, `terraform.tfstate.UNIX_TIME.backup`, `terraform.tfstate.d/`, and `.terraform.tfstate.lock.info` all at once. `tfplan` is the name we gave the plan file. Let's put the `.gitignore` in place and see what Git will track.

```console
$ cd ../files-demo
$ git init -q
$ git status --short -uall
?? .gitignore
?? modules/pet/main.tf
?? work/.terraform.lock.hcl
?? work/main.tf
```

What gets tracked are the configuration, the module, the lock file, and `.gitignore`.
