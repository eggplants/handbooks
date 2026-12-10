# `terraform init`: initialize the working directory

`terraform init` prepares in the working directory what a configuration needs to run. It downloads the providers the configuration uses, downloads modules, and prepares the place where state is stored (the backend). Run it first in a new working directory. When you have fetched a configuration that someone else wrote, run it once before `plan` as well.

## Run it in an empty directory

In a directory with no configuration, it finishes without downloading anything.

```console
$ cd empty
$ terraform init
Terraform initialized in an empty directory!

The directory has no Terraform configuration files. You may begin working
with Terraform immediately by creating Terraform configuration files.
```

The only thing missing is `*.tf` files, so this is not an error. Next, put a configuration there and run it again.

## Download providers

Write the configuration for this chapter's example in the `hello` directory. `required_providers` declares the providers to use and the range of versions to allow.

```console
$ cd ..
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

`version = "~> 3.9"` means 3.9 or higher and lower than 4.0. Run `terraform init`.

```console
$ terraform init
Initializing the backend...

Initializing provider plugins...
- Finding hashicorp/local versions matching "~> 2.9"...
- Finding hashicorp/random versions matching "~> 3.9"...
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (signed by HashiCorp)
- Installing hashicorp/local v2.9.1...
- Installed hashicorp/local v2.9.1 (signed by HashiCorp)

Terraform has created a lock file .terraform.lock.hcl to record the provider
selections it made above. Include this file in your version control repository
so that Terraform can guarantee to make the same selections by default when
you run "terraform init" in the future.

Terraform has been successfully initialized!

You may now begin working with Terraform. Try running "terraform plan" to see
any changes that are required for your infrastructure. All Terraform commands
should now work.

If you ever set or change modules or backend configuration for Terraform,
rerun this command to reinitialize your working directory. If you forget, other
commands will detect it and remind you to do so if necessary.
```

The "Finding ... versions matching" lines are the stage where Terraform looks for candidates narrowed down by the `version` in `required_providers`. It downloads the version it found at "Installing" and finishes installing at "Installed". `signed by HashiCorp` is the mark that tells you Terraform verified the signature and confirmed that HashiCorp itself signed the provider. When there are two or more providers, the order of the downloads may change from run to run.

## What was created

After `init`, two things have been added to the working directory.

```console
$ ls -A
.terraform  .terraform.lock.hcl  main.tf
$ du -sh .terraform
35M     .terraform
$ find .terraform -type f
.terraform/providers/registry.terraform.io/hashicorp/local/2.9.1/linux_amd64/terraform-provider-local_v2.9.1_x5
.terraform/providers/registry.terraform.io/hashicorp/local/2.9.1/linux_amd64/LICENSE.txt
.terraform/providers/registry.terraform.io/hashicorp/random/3.9.1/linux_amd64/terraform-provider-random_v3.9.1_x5
.terraform/providers/registry.terraform.io/hashicorp/random/3.9.1/linux_amd64/LICENSE.txt
```

The executables of the downloaded providers are inside `.terraform/`. In this example, `random` and `local` are about 18 MB each, and providers are copied for every working directory. If several working directories use the same providers, there is a way to share the downloads ([Speed up `terraform init` with the plugin cache](../recipes/plugin-cache.md)). You can rebuild `.terraform/` at any time with `init`, so do not put it under version control.

The other one, `.terraform.lock.hcl`, is a file that records the versions of the providers that were downloaded.

```console
$ cat .terraform.lock.hcl
# This file is maintained automatically by "terraform init".
# Manual edits may be lost in future updates.

provider "registry.terraform.io/hashicorp/local" {
  version     = "2.9.1"
  constraints = "~> 2.9"
  hashes = [
    "h1:qGLHCuYSus+uHNnoEL4SuJqOs5yrNOcB7gnuHoVqizo=",
    "zh:25606c7a5e308144fb627f6e31611bb52ff72bb9ae2d27af39673ab1a6b3c1bf",
...
  ]
}

provider "registry.terraform.io/hashicorp/random" {
  version     = "3.9.1"
  constraints = "~> 3.9"
  hashes = [
    "h1:g40qr7yDmIpaur4SsK5BcOda3HSo1RJ6zHVMqN4EJ+0=",
    "zh:05f4734c1f0be840b711b3eff259ebc5fca436784c728955b1678078466f48d7",
...
  ]
}
```

`version` holds the actual version, `constraints` the range written in the configuration, and `hashes` the values used to verify the downloaded files. This file goes **under version control**, so that when other people or CI run `init`, the same versions are selected. [The lock file and upgrades](../providers/lock.md) covers the mechanism in detail.

If you write what to exclude from version control in `.gitignore`, it looks like this.

```text
.terraform/
*.tfstate
*.tfstate.*
```

`*.tfstate` is the state file that appears on the following pages.

## You can run it any number of times

You can run `terraform init` as many times as you like. The help of the command also says that it does not delete your configuration or state. A version recorded in the lock file is the one chosen, and a provider already downloaded into `.terraform/` is used without being downloaded again. If only the lock file is left and `.terraform/` is missing, the recorded version is downloaded again.

```console
$ terraform init
Initializing the backend...

Initializing provider plugins...
- Reusing version 3.9.1 of hashicorp/random from the dependency lock file
- Reusing version 2.9.1 of hashicorp/local from the dependency lock file
- Using previously-installed hashicorp/local v2.9.1
- Using previously-installed hashicorp/random v3.9.1

Terraform has been successfully initialized!

You may now begin working with Terraform. Try running "terraform plan" to see
any changes that are required for your infrastructure. All Terraform commands
should now work.

If you ever set or change modules or backend configuration for Terraform,
rerun this command to reinitialize your working directory. If you forget, other
commands will detect it and remind you to do so if necessary.
```

"Reusing version" and "Using previously-installed" show that Terraform used the record in the lock file and what had already been downloaded.

## Run it again after changing the configuration

When you add providers or modules or change the backend, run `init` again. If you forget, the next `terraform plan` tells you. Let's add a resource from the `time` provider.

```hcl
resource "time_static" "start" {}
```

```console
$ terraform plan
╷
│ Error: Inconsistent dependency lock file
│
│ The following dependency selections recorded in the lock file are
│ inconsistent with the current configuration:
│   - provider registry.terraform.io/hashicorp/time: required by this configuration but no version is selected
│
│ To update the locked dependency selections to match a changed configuration,
│ run:
│   terraform init -upgrade
╵
```

The message points to `terraform init -upgrade`, but only the newly added provider is missing, so a plain `terraform init` without `-upgrade` is enough. When you run it, only the missing provider is downloaded.

```console
$ terraform init
Initializing the backend...

Initializing provider plugins...
- Reusing version 3.9.1 of hashicorp/random from the dependency lock file
- Reusing version 2.9.1 of hashicorp/local from the dependency lock file
- Finding latest version of hashicorp/time...
- Using previously-installed hashicorp/local v2.9.1
- Installing hashicorp/time v0.14.2...
- Installed hashicorp/time v0.14.2 (signed by HashiCorp)
- Using previously-installed hashicorp/random v3.9.1

Terraform has made some changes to the provider dependency selections recorded
in the .terraform.lock.hcl file. Review those changes and commit them to your
version control system if they represent changes you intended to make.

Terraform has been successfully initialized!

You may now begin working with Terraform. Try running "terraform plan" to see
any changes that are required for your infrastructure. All Terraform commands
should now work.

If you ever set or change modules or backend configuration for Terraform,
rerun this command to reinitialize your working directory. If you forget, other
commands will detect it and remind you to do so if necessary.
```

The line "Terraform has made some changes to the provider dependency selections" shows that a record for `time` was added to the lock file. Put the updated lock file under version control as well.

## Main options

These are the options of `init` that you will use most often.

| Option | What it does |
|---|---|
| `-upgrade` | Ignores the record in the lock file and picks the latest providers and modules again within the constraints |
| `-backend=false` | Skips initializing the backend. Use it when you only want to run `validate` |
| `-backend-config=...` | Supplies the settings of the `backend` block from a file or the command line |
| `-reconfigure` | Ignores the saved backend settings and initializes again exactly as the configuration files say |
| `-migrate-state` | When you change the backend, moves the existing state to the new location |
| `-input=false` | Does not ask questions. If a question is needed, it stops with an error |
| `-lockfile=readonly` | Does not rewrite the lock file. Stops with an error if a version that is not in the lock file is needed |
| `-plugin-dir=DIR` | Uses only the providers in `DIR` and downloads nothing from the network |
| `-from-module=SOURCE` | Copies the contents of a module into an empty directory before initializing |
| `-get=false` | Does not download modules |
| `-json` | Prints progress as JSON |

Options about the backend are covered in [`backend`: change where state is stored](../state/backend.md), and `-upgrade` and `-lockfile=readonly` in [The lock file and upgrades](../providers/lock.md).
