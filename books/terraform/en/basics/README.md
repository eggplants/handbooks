# Basic usage

Working with Terraform is a round trip: you write a configuration file, run `terraform init`, `terraform plan`, and `terraform apply` in that order, and check what was created. When you no longer need what you created, you remove it with `terraform destroy`.

![The steps go in the order write, init, plan, apply, and return to the writing step when you want to make a change. When you no longer need the resources, destroy removes them](../images/workflow.svg)

`terraform init` is a preparation you run at the start of each working directory, and you run it again when you change the modules, providers, or backend configuration. `plan` and `apply` are the center of your daily work. `plan` only shows a plan without changing anything, so it is safe to run as often as you like. `apply` and `destroy` are what actually change the infrastructure, and `terraform test`, covered in a later chapter, also creates and removes real resources by default.

## Working directory

Terraform reads all the `*.tf` files in the directory where you run the command (the working directory) and treats them as one configuration. It does not read subdirectories. How you name and split the files is up to you, and `main.tf` is only a conventional name. One working directory corresponds to one configuration, which is called the root module. [Modules](../modules/README.md) covers modules in detail.

As you run commands, files accumulate in the working directory.

| File | Created by | Version control |
|---|---|---|
| `.terraform/` | `init` | Exclude |
| `.terraform.lock.hcl` | `init` | Include |
| `terraform.tfstate` | `apply` | Exclude |

`.terraform/` holds the downloaded providers and modules. `.terraform.lock.hcl` records the versions and hashes of the providers that were selected. `terraform.tfstate` is the state file, which holds the record of what Terraform manages. [State](../state/README.md) covers how to handle the state file in detail. It can contain values such as passwords, so do not put it under version control.

## Examples in this chapter

This chapter uses `random_pet`, which makes a two-word name from random values, and `local_file`, which writes a sentence containing that name to a file (the page for `terraform init` also uses `time_static`, which records a time). Both come from providers that `hashicorp` distributes, and both touch only local files. You need no cloud account, and nothing you create is something you would mind losing.

From the next page on, we go in this order: `terraform init` for preparation, `terraform fmt` and `terraform validate` for checking the configuration you wrote, `terraform plan` to see the plan, `terraform apply` to apply it, and `terraform destroy` to remove what you created.
