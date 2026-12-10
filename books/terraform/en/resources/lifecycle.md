# `lifecycle`: change how replacement and deletion behave

How a resource behaves when it is created, updated, and deleted is decided by the provider. The `lifecycle` block lets you adjust, from the configuration side, part of that behavior: the order of replacement, whether deletion is allowed, and how changes are treated.

| Argument | What it does |
|---|---|
| `create_before_destroy` | When replacing, creates the new one first |
| `prevent_destroy` | Stops with an error if a plan would delete it |
| `ignore_changes` | Ignores differences in the listed arguments |
| `replace_triggered_by` | Replaces this resource when the listed resources change |
| `destroy` | When `false`, stops managing the resource without deleting it |
| `action_trigger` | Invokes actions along with changes to the resource ([`action`: actions and provisioners](../actions/README.md)) |
| `precondition`, `postcondition` | Verify assumptions and results ([`precondition` / `postcondition` / `check`: verify assumptions and results](conditions.md)) |

## `create_before_destroy`: create the new one first

By default, replacing a resource deletes the old one and then creates the new one. If a replacement happens while the old one is in use, it is unavailable in the meantime. With `create_before_destroy = true`, the order is reversed: the new one is created first, and the old one is deleted after.

Let's check the order of replacement with `triggers_replace` of `terraform_data`. First, the default order.

```console
$ mkdir order
$ cd order
```

```hcl
resource "terraform_data" "app" {
  triggers_replace = "v1"
}
```

Apply this configuration first, then rewrite `triggers_replace` to `"v2"` and apply once more.

```console
$ terraform apply -auto-approve | grep -E 'Creating|Destroying|complete'
terraform_data.app: Destroying... [id=5a8f9d8c-62c2-c2be-ccd3-21675f6c5d9d]
terraform_data.app: Destruction complete after 0s
terraform_data.app: Creating...
terraform_data.app: Creation complete after 0s [id=e478bbb8-c5e0-0bd3-2cfb-b19c3612361c]
Apply complete! Resources: 1 added, 0 changed, 1 destroyed.
```

The `Destroying...` of the old one comes first, followed by the `Creating...` of the new one. Next, add `create_before_destroy` and replace it again.

```hcl
resource "terraform_data" "app" {
  triggers_replace = "v2"

  lifecycle {
    create_before_destroy = true
  }
}
```

Apply this configuration first, then rewrite `triggers_replace` to `"v3"` and apply once more.

```console
$ terraform apply -auto-approve | grep -E 'Creating|Destroying|complete'
terraform_data.app: Creating...
terraform_data.app: Creation complete after 0s [id=e7d9daf0-cee2-5b18-ae30-80bd269e889c]
terraform_data.app (deposed object f399d6ef): Destroying... [id=e478bbb8-c5e0-0bd3-2cfb-b19c3612361c]
terraform_data.app: Destruction complete after 0s
Apply complete! Resources: 1 added, 0 changed, 1 destroyed.
```

The new one is created first, and then the old one is deleted. The old one has the name `deposed object`, and it remains in the state temporarily as something to delete. The plan symbol is `+/-`.

`create_before_destroy` can be used only when the old one and the new one can exist at the same time. Let's see what happens when you add it to a `local_file` that creates a file with the same file name.

```console
$ cd ..
$ mkdir same-name
$ cd same-name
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

resource "local_file" "f" {
  filename = "${path.module}/f.txt"
  content  = "v1\n"

  lifecycle {
    create_before_destroy = true
  }
}
```

Apply this configuration first, then rewrite `content` to `"v2\n"` and apply once more.

```console
$ ls
f.txt  main.tf  terraform.tfstate
$ terraform apply -auto-approve | grep -E 'Creating|Destroying|complete'
local_file.f: Creating...
local_file.f: Creation complete after 0s [id=870efcb9bdd84669a49ddd7a0b434a83bd44a935]
local_file.f (deposed object 12573e67): Destroying... [id=e1d35a6f7182bfbac1c45f6bfdc12419e06e8d59]
local_file.f: Destruction complete after 0s
Apply complete! Resources: 1 added, 0 changed, 1 destroyed.
$ ls
main.tf  terraform.tfstate  terraform.tfstate.backup
```

`apply` succeeded, but `f.txt` is gone. After the new file was created, deleting the old object removed the file at the same path. `create_before_destroy` cannot be used with a resource that creates something with the same name.

`create_before_destroy` also propagates to the resources it depends on. A resource that a `create_before_destroy` resource depends on creates its new one first when it is replaced, even if you did not set the option on it.

## `prevent_destroy`: stop deletion

A plan that deletes a resource with `prevent_destroy = true` fails with an error. A plan that replaces it also stops, because it includes deleting the old one. It is a setting to keep you from accidentally deleting data that must not be deleted.

```console
$ cd ..
$ mkdir prevent
$ cd prevent
```

```hcl
resource "terraform_data" "db" {
  input = "important"

  lifecycle {
    prevent_destroy = true
  }
}
```

```console
$ terraform destroy -auto-approve
terraform_data.db: Refreshing state... [id=bdc5c3e1-a8e3-5311-21c0-82f61d645583]

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  - destroy

Terraform planned the following actions, but then encountered a problem:

  # terraform_data.db will be destroyed
  - resource "terraform_data" "db" {
      - id     = "bdc5c3e1-a8e3-5311-21c0-82f61d645583" -> null
      - input  = "important" -> null
      - output = "important" -> null
    }

Plan: 0 to add, 0 to change, 1 to destroy.
╷
│ Error: Instance cannot be destroyed
│
│   on main.tf line 1:
│    1: resource "terraform_data" "db" {
│
│ Resource terraform_data.db has lifecycle.prevent_destroy set, but the plan
│ calls for this resource to be destroyed. To avoid this error and continue
│ with the plan, either disable lifecycle.prevent_destroy or reduce the scope
│ of the plan using the -target option.
╵
```

The error shows that deletion was stopped and the address of the resource it stopped. However, the protection applies only to plans made from this configuration. If you delete the whole `resource` block from the configuration, the `lifecycle` setting disappears with it, so the plan to delete is not stopped.

## `ignore_changes`: ignore differences

Sometimes a difference between the configuration and the real thing is acceptable. An example is a value that another system rewrites. If you list the names of arguments in `ignore_changes`, differences in those arguments do not appear in the plan.

```console
$ cd ..
$ mkdir ignore
$ cd ignore
```

```hcl
resource "terraform_data" "config" {
  input = "v1"

  lifecycle {
    ignore_changes = [input]
  }
}
```

After applying this configuration and rewriting `input` to `"v2"`, run `terraform plan`.

```console
$ terraform plan
terraform_data.config: Refreshing state... [id=908a7d1e-38ce-15f1-037c-619f91f77ffb]

No changes. Your infrastructure matches the configuration.

Terraform has compared your real infrastructure against your configuration and
found no differences, so no changes are needed.
```

Although `input` changed from `"v1"` to `"v2"`, the plan changes nothing. With `ignore_changes = all`, differences in all arguments are ignored. The values used at creation are applied, and later differences are ignored.

## `replace_triggered_by`: replace because another resource changed

You can list resources or attributes of resources in `replace_triggered_by`. If you list a resource, this resource is replaced when that resource is updated or replaced. If you list an attribute, this resource is replaced only when the value of that attribute changes. Even if the resource it belongs to is replaced, this resource is not replaced as long as the value of that attribute stays the same. Use it to link two resources that are not tied together by a reference.

```console
$ cd ..
$ mkdir trigger
$ cd trigger
```

```hcl
resource "terraform_data" "release" {
  input = "v1"
}

resource "terraform_data" "app" {
  input = "app"

  lifecycle {
    replace_triggered_by = [terraform_data.release]
  }
}
```

Apply this configuration first, then change the `input` of `release`.

```console
$ terraform plan -no-color | grep -E '^  # |^Plan:'
  # terraform_data.app will be replaced due to changes in replace_triggered_by
  # terraform_data.release will be updated in-place
Plan: 1 to add, 1 to change, 1 to destroy.
```

`release` is updated in place. `app` is replaced, triggered by the change to `release`, even though nothing about the configuration of `app` changed.

## `destroy`: stop managing without deleting

A resource with `destroy = false` is not deleted when a plan to delete it appears. It is only removed from the state.

```console
$ cd ..
$ mkdir keep
$ cd keep
```

```hcl
resource "terraform_data" "a" {
  input = "x"

  lifecycle {
    destroy = false
  }
}
```

```console
$ terraform destroy -auto-approve -no-color | grep -E 'Warning|^ - |Destroy complete'
Warning: Some objects will no longer be managed by Terraform
 - terraform_data.a
Destroy complete! Resources: 0 destroyed.
$ terraform state list
```

`terraform destroy` reports `Resources: 0 destroyed`. The warning tells you that only the state record is discarded and the real thing is not deleted. Because the real thing remains, when you want to manage it again, bring it back with `import` ([`import`: bring an existing resource under management](../refactor/import.md)).
