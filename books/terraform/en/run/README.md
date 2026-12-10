# Controlling plan and apply

[`terraform plan`: preview the changes](../basics/plan.md) has the list of options for `terraform plan` and `terraform apply`. Some of them are hard to tell apart from the list alone, so we run them and check. The ones covered are `-target`, which narrows the scope of the plan; the refresh options, which change how much of the real world is read; `-parallelism`, which sets how many operations run at once; and `-input=false`, which turns off questions.

The demonstration uses two files. With `local_file`, just deleting the file by hand turns it into a "resource that was changed outside Terraform".

```console
$ mkdir run-demo
$ cd run-demo
```

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.5"
    }
  }
}

resource "local_file" "a" {
  filename = "a.txt"
  content  = "a\n"
}

resource "local_file" "b" {
  filename = "b.txt"
  content  = "b\n"
}
```

Starting from this configuration after `terraform init` and `terraform apply`, we create two kinds of drift. On the configuration side, we change the contents of `b.txt`.

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.5"
    }
  }
}

resource "local_file" "a" {
  filename = "a.txt"
  content  = "a\n"
}

resource "local_file" "b" {
  filename = "b.txt"
  content  = "b2\n"
}
```

On the real side, we delete `a.txt` outside Terraform.

```console
$ rm a.txt
$ terraform plan -no-color | grep -E '^  # |^Plan:'
  # local_file.a will be created
  # local_file.b must be replaced
Plan: 2 to add, 0 to change, 1 to destroy.
```

The plan now includes creating `local_file.a` and replacing `local_file.b`.

## `-target`: narrow the scope

With `-target=ADDRESS`, only the specified resource and what it depends on become the target of the plan (in a `-destroy` plan, what depends on the specified resource is included instead). Let's specify only `b`.

```console
$ terraform plan -target=local_file.b -no-color | grep -E '^  # |^Plan:'
  # local_file.b must be replaced
Plan: 1 to add, 0 to change, 1 to destroy.
```

The creation of `a` dropped out of the plan. A warning appears at this point.

```console
$ terraform plan -target=local_file.b -no-color | sed -n '/^Warning/,/^specifically suggests/p'
Warning: Resource targeting is in effect

You are creating a plan with the -target option, which means that the result of
this plan may not represent all of the changes requested by the current
configuration.

The -target option is not for routine use, and is provided only for exceptional
situations such as recovering from errors or mistakes, or when Terraform
specifically suggests to use it as part of an error message.
```

As the warning says, `-target` is not for routine use. It exists for exceptional situations such as recovering from an error. A plan made with `-target` does not reflect the whole configuration, so if you `apply` it as it is, the changes that dropped out of the plan remain pending.

## Whether to check for external changes

Before it makes a plan, `plan` reads the current state of the real things through the providers. This reading is the **refresh**. The refresh finds things that were changed from outside Terraform.

We compare plans for the same state while changing the options. From the output we pull out only the resources that were refreshed (`Refreshing state...`) and the changes that entered the plan (`# ...`).

With no option, all resources are refreshed.

```console
$ terraform plan -no-color | grep -E 'Refreshing state|^  # |^Plan:'
local_file.b: Refreshing state... [id=89e6c98d92887913cadf06b2adb97f26cde4849b]
local_file.a: Refreshing state... [id=3f786850e387550fdab836ed7e6dc881de23001b]
  # local_file.a will be created
  # local_file.b must be replaced
Plan: 2 to add, 0 to change, 1 to destroy.
```

`-refresh=false` skips the refresh. It uses the values recorded in the state as the values of the real things, so it does not notice that `a.txt` is gone.

```console
$ terraform plan -refresh=false -no-color | grep -E 'Refreshing state|^  # |^Plan:'
  # local_file.b must be replaced
Plan: 1 to add, 0 to change, 1 to destroy.
```

`-minimal-refresh` first builds a plan from the recorded state, then refreshes only the resources that got changes and builds the plan again. Resources that will be destroyed are not refreshed. In this example only `b`, whose configuration we changed, gets a change, so only `b` was refreshed. `a` is not refreshed, so it does not notice that it is gone.

```console
$ terraform plan -minimal-refresh -no-color | grep -E 'Refreshing state|^  # |^Plan:'
local_file.b: Refreshing state... [id=89e6c98d92887913cadf06b2adb97f26cde4849b]
  # local_file.b must be replaced
Plan: 1 to add, 0 to change, 1 to destroy.
```

`-refresh-only` is a different kind of plan. It only takes the external changes found by the refresh into the state, and the work of matching the configuration is not part of the plan.

```console
$ terraform plan -refresh-only -no-color | grep -E 'Refreshing state|^  # |^Plan:|Objects have changed'
local_file.a: Refreshing state... [id=3f786850e387550fdab836ed7e6dc881de23001b]
local_file.b: Refreshing state... [id=89e6c98d92887913cadf06b2adb97f26cde4849b]
Note: Objects have changed outside of Terraform
  # local_file.a has been deleted
```

| Option | What is refreshed | Notices external changes |
|---|---|---|
| None | Everything | Yes |
| `-refresh=false` | Nothing | No |
| `-minimal-refresh` | Only what gets changes in the first plan (not what will be destroyed) | Only for what gets changes |
| `-refresh-only` | Everything | Yes (only brings them into the state) |

A refresh calls the APIs of the real things, so it takes time when there are many resources. Skipping the refresh makes planning faster, but the plan is then built on old records.

## `-parallelism`: how many operations run at once

Terraform operates on resources that have no dependency between them at the same time. The upper limit on how many run at once is 10 by default. Change this limit with `-parallelism=n`.

We use three wait resources (`terraform init` has already been run). They have no dependencies between them, so creating them at the same time finishes in the time of one.

```console
$ mkdir ../run-parallel
$ cd ../run-parallel
```

```hcl
terraform {
  required_providers {
    time = {
      source  = "hashicorp/time"
      version = "~> 0.14"
    }
  }
}

resource "time_sleep" "s1" {
  create_duration = "3s"
}

resource "time_sleep" "s2" {
  create_duration = "3s"
}

resource "time_sleep" "s3" {
  create_duration = "3s"
}
```

```console
$ SECONDS=0; terraform apply -auto-approve -no-color > /dev/null; echo "${SECONDS} seconds"
3 seconds
```

First delete what was created with `terraform destroy -auto-approve`, then create the resources one at a time with `-parallelism=1`.

```console
$ SECONDS=0; terraform apply -auto-approve -parallelism=1 -no-color > /dev/null; echo "${SECONDS} seconds"
10 seconds
```

Lowering the limit reduces the number of API calls made at once. Use it when the provider's API limits how many requests it accepts at once.

## `-input=false`: do not ask questions

If a variable has no value, Terraform asks for one at the terminal. In CI, where no one is there to answer, it is clearer to end with an error without asking. With `-input=false`, it ends with an error and does not ask. What it stops is the questions about values such as variables; the approval question of `apply` is not stopped. To skip the approval, use `-auto-approve` or a saved plan.

```console
$ mkdir ../run-input
$ cd ../run-input
```

```hcl
variable "name" {
  type = string
}

output "greeting" {
  value = "hello, ${var.name}"
}
```

```console
$ terraform plan -input=false -no-color

Error: No value for required variable

  on main.tf line 1:
   1: variable "name" {

The root module input variable "name" is not set, and has no default value. Use
a -var or -var-file command line argument to provide a value for this variable.
```
