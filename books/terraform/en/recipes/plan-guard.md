# Inspect a plan with `jq` and stop CI

When you let CI run all the way through `terraform apply` automatically, the worry is an unintended deletion. A change to the configuration can unexpectedly cause a resource to be replaced. `prevent_destroy` in `lifecycle` stops deletion resource by resource, but if you delete the whole `resource` block, the protection inside the configuration disappears with it ([`lifecycle`: change how replacement and deletion behave](../resources/lifecycle.md)). A check that lives outside the configuration can stop such changes too.

We build that check from the JSON of a plan file and `jq`. The flow is as follows.

1. Save the plan with `terraform plan -out=tfplan`.
2. Check the output of `terraform show -json tfplan` with `jq`.
3. Run `terraform apply tfplan` only when the check passes.

## Find deletions in the plan's JSON

In the JSON of a plan, the changes for each resource are in `resource_changes`. `change.actions` holds the planned operations, and `action_reason` holds the reason.

For the demonstration, we create four resources.

```console
$ mkdir guard-demo
$ cd guard-demo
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

resource "random_pet" "keep" {}

resource "random_pet" "replace_me" {
  length = 2
}

resource "random_pet" "drop_me" {}

resource "terraform_data" "update_me" {
  input = "v1"
}
```

Now we change the configuration. We change the `length` of `replace_me`, delete the `drop_me` block, and change the `input` of `update_me`. We also add a new resource, `new`.

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
  }
}

resource "random_pet" "keep" {}

resource "random_pet" "replace_me" {
  length = 3
}

resource "random_pet" "new" {}

resource "terraform_data" "update_me" {
  input = "v2"
}
```

```console
$ terraform plan -out=tfplan -no-color > /dev/null
$ terraform show -json tfplan | jq -c '.resource_changes[] | {address, actions: .change.actions, reason: .action_reason}'
{"address":"random_pet.drop_me","actions":["delete"],"reason":"delete_because_no_resource_config"}
{"address":"random_pet.keep","actions":["no-op"],"reason":null}
{"address":"random_pet.new","actions":["create"],"reason":null}
{"address":"random_pet.replace_me","actions":["delete","create"],"reason":"replace_because_cannot_update"}
{"address":"terraform_data.update_me","actions":["update"],"reason":null}
```

Read the values of `actions` as follows.

| `actions` | Meaning |
|---|---|
| `["no-op"]` | Does nothing |
| `["create"]` | Creates it |
| `["update"]` | Updates it in place |
| `["delete"]` | Deletes it |
| `["delete", "create"]` | Deletes it and then creates it (replacement) |
| `["create", "delete"]` | Creates it and then deletes it (replacement with `create_before_destroy`) |
| `["forget"]` | Removes it from the state (`destroy = false` in a `removed` block) |
| `["read"]` | Reads a data source (when the read is put off until `apply`) |

`action_reason` is the reason the action was chosen. Most are reasons for a deletion or replacement, but when the read of a data source is put off until `apply`, a value such as `read_because_config_unknown` is attached as well. The output above showed `delete_because_no_resource_config`, for a resource that disappeared from the configuration, and `replace_because_cannot_update`, for a change that cannot be made in place. When you specify it with `-replace`, it is `replace_by_request`, and when the resource carries a mark, it is `replace_because_tainted`.

A change that includes a deletion is one whose `actions` contains `"delete"`. Replacements are included.

```console
$ terraform show -json tfplan | jq -r '.resource_changes[] | select(.change.actions | index("delete")) | .address'
random_pet.drop_me
random_pet.replace_me
```

## The check script

We turn this check into a script. If it finds a plan that contains deletions, it prints the list and ends in failure. For a deletion you intended, let it through with the environment variable `ALLOW_DESTROY=yes`.

```sh
#!/bin/sh
# Usage: sh check-plan.sh tfplan
set -eu

plan=$1
json=$(terraform show -json "$plan")
found=$(printf '%s' "$json" | jq -r '
  (.resource_changes // [])[]
  | select(.change.actions | index("delete"))
  | "  \(.address)  (\(.action_reason // "-"))"')

if [ -n "$found" ] && [ "${ALLOW_DESTROY:-no}" != "yes" ]; then
  echo "The plan contains deletions:" >&2
  echo "$found" >&2
  exit 1
fi
```

`// "-"` and `// []` in `jq` are the values to use instead when the value is `null`. `resource_changes` does not appear in the JSON of a plan that has no resources at all, so `// []` makes it an empty array. The result of `terraform show` is received in a separate assignment, not through a pipe. If you connect them with a pipe, `sh` looks only at the exit code of the last `jq` even when `terraform show` fails, so the check lets a broken plan file through.

We check the plan from earlier.

```console
$ sh check-plan.sh tfplan; echo "exit code: $?"
The plan contains deletions:
  random_pet.drop_me  (delete_because_no_resource_config)
  random_pet.replace_me  (replace_because_cannot_update)
exit code: 1
```

It found two resources and stopped with exit code 1. If the deletion is intended, add `ALLOW_DESTROY=yes`.

```console
$ ALLOW_DESTROY=yes sh check-plan.sh tfplan; echo "exit code: $?"
exit code: 0
```

## Other examples of checks

With the fields of `resource_changes`, you can check other conditions too.

| Field | Contents |
|---|---|
| `.address` | The address of the resource |
| `.type` | The type of the resource |
| `.change.actions` | The planned operations |
| `.action_reason` | The reason the action was chosen (not always present) |

To narrow down by resource type, use `.type`. For example, let's count how many changes there are to `random_pet`.

```console
$ terraform show -json tfplan | jq '[.resource_changes[] | select(.type == "random_pet" and (.change.actions != ["no-op"]))] | length'
3
```

To decide by exit code, use `jq -e`. `jq -e` ends with exit code 1 when its last output is `false` or `null`.

```console
$ terraform show -json tfplan | jq -e '[.resource_changes[] | select(.change.actions | index("delete"))] | length == 0'; echo "exit code: $?"
false
exit code: 1
```

## Connect planning to applying

If you join them with `&&`, `apply` does not run when the check fails.

```console
$ sh check-plan.sh tfplan && terraform apply -no-color tfplan; echo "exit code: $?"
The plan contains deletions:
  random_pet.drop_me  (delete_because_no_resource_config)
  random_pet.replace_me  (replace_because_cannot_update)
exit code: 1
```

A plan that contains no deletion is applied as it is. We keep `drop_me`, put `replace_me` back as it was, and make the plan again.

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
  }
}

resource "random_pet" "keep" {}

resource "random_pet" "replace_me" {
  length = 2
}

resource "random_pet" "drop_me" {}

resource "random_pet" "new" {}

resource "terraform_data" "update_me" {
  input = "v2"
}
```

```console
$ terraform plan -out=tfplan -no-color > /dev/null
$ sh check-plan.sh tfplan && terraform apply -no-color tfplan > apply.log; echo "exit code: $?"
exit code: 0
$ tail -1 apply.log
Apply complete! Resources: 1 added, 1 changed, 0 destroyed.
```

The plan only creates `new` and updates `update_me`, so it passed the check and was applied.
