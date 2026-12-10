# `action`: actions and provisioners

What Terraform manages is the state of resources. The results of operations such as create, change, and delete stay in the state. On the other hand, some operations, such as "run a command once", "send a notification", or "invalidate a cache", are just carried out and leave no result in the state. Two mechanisms let you write such operations in a configuration: **actions** and **provisioners**.

![An action is invoked before or after a resource is created or updated, or on its own from a command. A provisioner runs from inside the resource when the resource is created or deleted](../images/action.svg)

## Actions

An action is an operation that a provider defines. You write its configuration in an `action` block with a type and a name. The `hashicorp/local` provider has an action called `local_command` that runs a command.

You can find out which provider has which actions with `terraform providers schema -json`.

```console
$ mkdir actions-demo
$ cd actions-demo
```

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.9"
    }
  }
}

action "local_command" "hello" {
  config {
    command   = "echo"
    arguments = ["hello from an action"]
  }
}

resource "terraform_data" "app" {
  input = "v1"

  lifecycle {
    action_trigger {
      events  = [after_create, after_update]
      actions = [action.local_command.hello]
    }
  }
}
```

```console
$ terraform providers schema -json | jq -c '.provider_schemas | to_entries[] | {provider: .key, actions: (.value.action_schemas // {} | keys)}'
{"provider":"registry.terraform.io/hashicorp/local","actions":["local_command"]}
{"provider":"terraform.io/builtin/terraform","actions":[]}
$ terraform providers schema -json | jq -c '.provider_schemas["registry.terraform.io/hashicorp/local"].action_schemas.local_command.block.attributes | keys'
["arguments","command","environment","stdin","working_directory"]
```

The arguments of `local_command` are `command`, `arguments`, `environment`, `stdin`, and `working_directory`.

### Invoke along with a resource change

`action_trigger` inside the `lifecycle` block ties an action to a resource change.

| Argument | Meaning |
|---|---|
| `events` | When to invoke the action. Choose from `before_create`, `after_create`, `before_update`, `after_update`, `before_destroy`, `after_destroy` |
| `actions` | The actions to invoke, written as `action.TYPE.NAME` |
| `condition` | Invoke only when true |
| `on_failure` | How to handle a failure of the action |

The configuration above invokes `hello` after `terraform_data.app` is created and updated. The plan lists the actions to be invoked after the resource change.

```console
$ terraform plan -no-color | sed -n '/Terraform will perform/,/^Plan:/p'
Terraform will perform the following actions:

  # terraform_data.app will be created
  + resource "terraform_data" "app" {
      + id     = (known after apply)
      + input  = "v1"
      + output = (known after apply)
    }

    # Actions to be invoked after this change in order:
    # action.local_command.hello
    action "local_command" "hello" {
        config {
            arguments = [
                "hello from an action",
            ]
            command   = "echo"
        }
    }


Plan: 1 to add, 0 to change, 0 to destroy. Actions: 1 to invoke.
```

`Actions: 1 to invoke.` is attached to the end of the `Plan:` line. When you apply, the action is invoked after the resource is created.

```console
$ terraform apply -auto-approve -no-color | sed -n '/^Action started/,/^Apply complete/p'
Action started: action.local_command.hello (triggered by terraform_data.app)
Action action.local_command.hello (triggered by terraform_data.app):

hello from an action


Action complete: action.local_command.hello (triggered by terraform_data.app)
terraform_data.app: Creation complete after 0s [id=23a1cf45-2185-f0f5-bc25-4c7bea685228]

Apply complete! Resources: 1 added, 0 changed, 0 destroyed. Actions: 1 invoked.
```

`triggered by terraform_data.app` is the caller. When the resource has no changes, the action is not invoked.

```console
$ terraform apply -auto-approve -no-color | grep -E 'Action|Apply complete|No changes'
No changes. Your infrastructure matches the configuration.
Apply complete! Resources: 0 added, 0 changed, 0 destroyed.
```

If you change the `input` of `terraform_data.app`, the action is invoked again by `after_update`.

```console
$ sed -i 's/"v1"/"v2"/' main.tf
$ terraform apply -auto-approve -no-color | sed -n '/^Action started/,/^Apply complete/p'
Action started: action.local_command.hello (triggered by terraform_data.app)
Action action.local_command.hello (triggered by terraform_data.app):

hello from an action


Action complete: action.local_command.hello (triggered by terraform_data.app)
terraform_data.app: Modifications complete after 0s [id=23a1cf45-2185-f0f5-bc25-4c7bea685228]

Apply complete! Resources: 0 added, 1 changed, 0 destroyed. Actions: 1 invoked.
```

### Invoke on its own from a command

To invoke only an action even when no resource has changed, use `terraform apply -invoke=action.TYPE.NAME`.

```console
$ terraform apply -invoke=action.local_command.hello -auto-approve -no-color | sed -n '/^Action started/,/^Apply complete/p'
Action started: action.local_command.hello (triggered by CLI)
Action action.local_command.hello (triggered by CLI):

hello from an action


Action complete: action.local_command.hello (triggered by CLI)

Apply complete! Resources: 0 added, 0 changed, 0 destroyed. Actions: 1 invoked.
```

`triggered by CLI` appears. `-invoke` is not listed in `terraform apply -help`, but it works. You can specify only one action at a time.

```console
$ terraform apply -invoke=action.local_command.hello -invoke=action.local_command.hello -auto-approve -no-color 2>&1 | grep -A2 '^Error'
Error: Invalid arguments

Only one action can be invoked at a time.
```

### Add a condition

If `condition` is `false`, the action is not invoked. We switch whether to invoke it with the variable `notify`. `condition` cannot be written in an `action_trigger` that includes `before_destroy` or `after_destroy` (it is an error, `Condition on destroy action`).

```console
$ cd ..
$ mkdir actions-condition
$ cd actions-condition
```

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.9"
    }
  }
}

variable "notify" {
  type    = bool
  default = false
}

action "local_command" "hello" {
  config {
    command   = "echo"
    arguments = ["hello"]
  }
}

resource "terraform_data" "app" {
  input = "v1"

  lifecycle {
    action_trigger {
      events    = [after_create]
      condition = var.notify
      actions   = [action.local_command.hello]
    }
  }
}
```

```console
$ terraform apply -auto-approve -no-color | grep -E 'Action|Apply complete'
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
```

`notify` is `false` (the default), so the action was not invoked. Let's replace the resource and set `notify` to `true`.

```console
$ terraform apply -auto-approve -replace=terraform_data.app -var notify=true -no-color | sed -n '/^Action started/,/^Apply complete/p'
Action started: action.local_command.hello (triggered by terraform_data.app)
Action action.local_command.hello (triggered by terraform_data.app):

hello


Action complete: action.local_command.hello (triggered by terraform_data.app)
terraform_data.app: Creation complete after 0s [id=bfc6d9cf-aeb8-f9bb-8f7c-27a6a7359106]

Apply complete! Resources: 1 added, 0 changed, 1 destroyed. Actions: 1 invoked.
```

This time the action was invoked after creation.

There is a caution when you use variables in `condition`. In 1.17.3, the version we checked, `terraform destroy` failed with an error when `condition` referred to an input variable (`var.`) or a local value (`local.`).

```console
$ terraform destroy -auto-approve -no-color 2>&1 | grep -E '^Error|^Destroy complete'
Error: Reference to uninitialized variable
```

When we rewrote `condition` as a constant or as an expression using `terraform.workspace`, the deletion worked. If you use `terraform destroy` with a configuration that switches actions by variables, you need to rewrite the `condition` before deleting.

### When an action fails

How a failed action is handled is decided by `on_failure`. We look at the difference between its three values with the `false` command, which always fails.

```console
$ cd ..
$ mkdir actions-failure
$ cd actions-failure
```

If you do not write `on_failure`, it is `halt`.

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.9"
    }
  }
}

action "local_command" "broken" {
  config {
    command = "false"
  }
}

resource "terraform_data" "app" {
  input = "v1"

  lifecycle {
    action_trigger {
      events  = [after_create]
      actions = [action.local_command.broken]
    }
  }
}
```

```console
$ terraform apply -auto-approve -no-color > /dev/null 2>&1; echo $?
1
$ terraform state list
terraform_data.app
$ terraform plan -no-color | grep -E 'No changes|Plan:'
No changes. Your infrastructure matches the configuration.
```

With `halt`, the apply ends as a failure (exit code 1). However, the resource stayed in the state. The next plan has no changes. A failed action is not retried automatically.

`on_failure = continue` turns the failure into a warning and continues the apply. After removing the resource from the previous example with `terraform destroy`, rewrite the configuration as follows and create it anew.

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.9"
    }
  }
}

action "local_command" "broken" {
  config {
    command = "false"
  }
}

resource "terraform_data" "app" {
  input = "v1"

  lifecycle {
    action_trigger {
      events     = [after_create]
      actions    = [action.local_command.broken]
      on_failure = continue
    }
  }
}
```

```console
$ terraform apply -auto-approve -no-color > apply.log 2>&1; echo $?
0
$ grep -E '^Warning|Apply complete' apply.log
Warning: Command Execution Failed
Apply complete! Resources: 1 added, 0 changed, 0 destroyed. Actions: 1 invoked, 1 failed.
```

The exit code is 0, a warning appears, and it is counted as `Actions: 1 invoked, 1 failed.`

`on_failure = taint` marks the resource that was just created as "broken". In the next plan, the resource becomes a target for replacement, and the action is invoked again. Here too, first remove the resource with `terraform destroy`, then rewrite the configuration and create it anew.

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.9"
    }
  }
}

action "local_command" "broken" {
  config {
    command = "false"
  }
}

resource "terraform_data" "app" {
  input = "v1"

  lifecycle {
    action_trigger {
      events     = [after_create]
      actions    = [action.local_command.broken]
      on_failure = taint
    }
  }
}
```

```console
$ terraform apply -auto-approve -no-color > /dev/null 2>&1; echo $?
1
$ terraform plan -no-color | grep -E 'tainted|Plan:'
  # terraform_data.app is tainted, so must be replaced
Plan: 1 to add, 0 to change, 1 to destroy. Actions: 1 to invoke.
```

| `on_failure` | Apply | The created resource | Next plan |
|---|---|---|---|
| `halt` (default) | Ends in failure | Stays in the state | No changes |
| `continue` | Continues with a warning | Stays in the state | No changes |
| `taint` | Ends in failure | Gets the mark | Replaces |

The table describes what happens on creation. If an action invoked on deletion (`before_destroy`, `after_destroy`) fails, the apply does not stop even with `halt`. The failure becomes a warning, `terraform destroy` continues, and it ends with exit code 0.

## Provisioners

A provisioner is a mechanism that runs a command from inside a resource when the resource is created or deleted. You write a `provisioner` block inside the resource. `local-exec` runs the command on the machine where Terraform is running.

```console
$ cd ..
$ mkdir provisioner-demo
$ cd provisioner-demo
```

```hcl
resource "terraform_data" "app" {
  input = "v1"

  provisioner "local-exec" {
    command = "echo created ${self.input} > provisioned.txt"
  }

  provisioner "local-exec" {
    when    = destroy
    command = "echo destroyed ${self.input} >> provisioned.txt"
  }
}
```

`self` is the resource that owns the provisioner. A provisioner with `when = destroy` runs when the resource is deleted. One without it runs at creation.

```console
$ terraform apply -auto-approve -no-color | grep -E 'Provisioning|Executing|Apply complete'
terraform_data.app: Provisioning with 'local-exec'...
terraform_data.app (local-exec): Executing: ["/bin/sh" "-c" "echo created v1 > provisioned.txt"]
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
$ cat provisioned.txt
created v1
```

### The result of a provisioner does not stay in the state

Let's delete the file that the creation-time provisioner made.

```console
$ rm provisioned.txt
$ terraform plan -no-color | grep -E 'No changes|Plan:'
No changes. Your infrastructure matches the configuration.
```

Terraform does not notice that the file is gone, because what the provisioner did is not recorded in the state.

A creation-time provisioner does not run when you update the resource.

```console
$ sed -i 's/"v1"/"v2"/' main.tf
$ terraform apply -auto-approve -no-color | grep -E 'Executing|Apply complete'
Apply complete! Resources: 0 added, 1 changed, 0 destroyed.
$ ls provisioned.txt
ls: cannot access 'provisioned.txt': No such file or directory
```

It runs only at creation, so `provisioned.txt` was not made again. A deletion-time provisioner runs just before deletion.

```console
$ terraform destroy -auto-approve -no-color | grep -E 'Executing|Destroy complete'
terraform_data.app (local-exec): Executing: ["/bin/sh" "-c" "echo destroyed v2 >> provisioned.txt"]
Destroy complete! Resources: 1 destroyed.
$ cat provisioned.txt
destroyed v2
```

`self.input` at deletion was `v2`, the value after the update.

### When a provisioner fails

If a creation-time provisioner fails, the resource is marked as having failed to be created.

```hcl
resource "terraform_data" "app" {
  provisioner "local-exec" {
    command = "echo boom >&2; exit 3"
  }
}
```

```console
$ terraform apply -auto-approve -no-color 2>&1 | grep -E '^Error|Error running'
Error: local-exec provisioner error
Error running command 'echo boom >&2; exit 3': exit status 3. Output: boom
$ terraform state list
terraform_data.app
$ terraform plan -no-color | grep -E 'tainted|Plan:'
  # terraform_data.app is tainted, so must be replaced
Plan: 1 to add, 0 to change, 1 to destroy.
```

The resource stays in the state, but it is marked `tainted` and becomes a target for replacement in the next plan. Provisioners have `on_failure` too; with `continue`, the failure is ignored and the apply goes on (the default is `fail`). When a provisioner that runs on deletion fails, `terraform destroy` ends in failure, and the resource stays in the state without a mark.

## Which to use

| | Action | Provisioner |
|---|---|---|
| Where you write it | `action` blocks, and `action_trigger` in a resource | A `provisioner` block inside a resource |
| When it is invoked | Before and after create, update, and delete. Can also be invoked on its own with `-invoke` | At creation and at deletion |
| Shown in the plan | Appears as `Actions: 1 to invoke` | Does not appear |
| When it fails | You can choose from `halt`, `continue`, and `taint` with `on_failure` | On creation, the resource gets a mark. With `on_failure = continue`, the failure can be ignored |

Neither leaves its result in the state. When you want Terraform to manage the result of a command, first check whether a provider has a resource that corresponds to that command. As we saw above, Terraform cannot verify the result of a provisioner.
