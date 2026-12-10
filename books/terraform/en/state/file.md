# The state file and `terraform state`

## Read the state file

The state file is JSON. Apply a configuration that creates one `random_pet`, and read the contents.

```console
$ mkdir file-demo
$ cd file-demo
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

resource "random_pet" "name" {
  length = 2
}

output "pet" {
  value = random_pet.name.id
}
```

Look at the top-level keys.

```console
$ jq 'del(.resources)' terraform.tfstate
{
  "version": 4,
  "terraform_version": "1.17.3",
  "serial": 2,
  "lineage": "d77d6165-69da-5241-7a8d-1e8ebf2150df",
  "outputs": {
    "pet": {
      "value": "ample-hookworm",
      "type": "string"
    }
  },
  "check_results": null
}
```

| Key | Meaning |
|---|---|
| `version` | The version of the state file format |
| `terraform_version` | The Terraform version that last wrote it |
| `serial` | A serial number that increases with every update |
| `lineage` | An ID for the lineage of this state. It is decided when the state is created and does not change |
| `outputs` | Output values |
| `resources` | The list of resources |
| `check_results` | The results of the checks in `check` blocks (`null` when there are no `check` blocks) |

`serial` and `lineage` are used to keep you from overwriting with the wrong state. If you try to write a state with a different `lineage` over the current state, Terraform stops.

Each entry in `resources` holds the resource's type, name, provider, and instance attributes.

```console
$ jq '.resources[0] | {mode, type, name, provider, attributes: .instances[0].attributes}' terraform.tfstate
{
  "mode": "managed",
  "type": "random_pet",
  "name": "name",
  "provider": "provider[\"registry.terraform.io/hashicorp/random\"]",
  "attributes": {
    "id": "ample-hookworm",
    "keepers": null,
    "length": 2,
    "prefix": null,
    "separator": "-"
  }
}
```

Avoid reading the state file directly from scripts. Its format can change between Terraform versions. If you only want values, use `terraform output -json` or `terraform show -json` ([`-json`: machine-readable output](../run/json.md)).

## The `terraform state` commands

The `terraform state` subcommands let you inspect and change the state safely.

| Command | What it does |
|---|---|
| `state identities` | The list of resource identities (`-json` is required) |
| `state list` | Lists the addresses of the resources in the state |
| `state show ADDR` | Displays the attributes of one resource |
| `state mv SRC DEST` | Changes the address of a resource |
| `state rm ADDR` | Removes a resource from the state (the real thing is not deleted) |
| `state pull` | Writes the state to standard output |
| `state push FILE` | Replaces the state with a state file |
| `state replace-provider` | Rewrites the source of a provider in the state |

```console
$ terraform state list
random_pet.name
$ terraform state show random_pet.name
# random_pet.name:
resource "random_pet" "name" {
    id        = "ample-hookworm"
    length    = 2
    separator = "-"
}
$ terraform state show -json random_pet.name | jq -c '.resource | {type, name, values}'
{"type":"random_pet","name":"name","values":{"id":"ample-hookworm","keepers":null,"length":2,"prefix":null,"separator":"-"}}
```

`terraform state show -json` displays the attributes of one resource as JSON.

### `state mv`: change an address

If you change a resource's name in the configuration, Terraform tries to delete the old resource and create a new one. When you want to change only the name without recreating the real thing, change the address in the state with `state mv`.

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
  }
}

resource "random_pet" "renamed" {
  length = 2
}

output "pet" {
  value = random_pet.renamed.id
}
```

When you change only the name in the configuration to `renamed`, the address in the state is still `name`.

```console
$ terraform plan -no-color | grep -E '^  # |^Plan:'
  # random_pet.name will be destroyed
  # (because random_pet.name is not in configuration)
  # random_pet.renamed will be created
Plan: 1 to add, 0 to change, 1 to destroy.
```

The plan is to delete the old `name` and create a new `renamed`. Let's move the address in the state.

```console
$ terraform state mv random_pet.name random_pet.renamed
Move "random_pet.name" to "random_pet.renamed"
Successfully moved 1 object(s).
$ terraform plan -no-color | grep -E 'No changes|^Plan:'
No changes. Your infrastructure matches the configuration.
$ ls
main.tf  terraform.tfstate  terraform.tfstate.1796852007.backup
```

The difference is gone. `state mv` rewrites the state directly, so a backup is made before it runs. When you want to keep the rename in the configuration files and share it with the team, use a `moved` block ([`moved`: rename a resource](../refactor/moved.md)).

### `state rm`: remove from the state

`state rm` removes a resource from the state. The real thing is not deleted and remains. Terraform forgets the resource.

```console
$ terraform state rm random_pet.renamed
Removed random_pet.renamed
Successfully removed 1 resource instance(s).
$ terraform state list
```

A resource removed from the state, if it is still in the configuration, shows up in the next `plan` as one to create anew. If you only want to stop managing it, delete it from the configuration too. To record in the configuration the intention to stop managing it, use a `removed` block ([`removed`: stop managing a resource](../refactor/removed.md)).

### `state pull`

`terraform state pull` writes the state to standard output. It reads the state the same way even when the backend is remote. Use it for backups and investigation.

```console
$ terraform state pull | jq '{serial, lineage, resources: (.resources | length)}'
{
  "serial": 4,
  "lineage": "d77d6165-69da-5241-7a8d-1e8ebf2150df",
  "resources": 0
}
```

`state push` replaces the state. Overwriting with the wrong state loses the records of resources. Use it only when you have a settled procedure, such as recovering from a failure. A state with a different `lineage`, or with a smaller `serial`, is rejected by default. With `-force`, the check is skipped and the state is overwritten.

## Backups

With local state, commands that rewrite the state keep the state from before the rewrite as a backup. `terraform apply` leaves `terraform.tfstate.backup` (a copy of the previous generation). `state mv`, `state rm`, and `state replace-provider` create a file named `terraform.tfstate.<UNIX time>.backup`. You can change where backups go with `-backup`. For the state of a remote backend, generations are kept by a feature of the backend (such as S3 versioning).
