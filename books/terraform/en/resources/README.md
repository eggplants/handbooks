# Resources and data sources

The center of a Terraform configuration is two things: resources and data sources. A resource declares something that Terraform creates, changes, and deletes. A data source brings in information about something that already exists, read-only.

| | Resource (`resource`) | Data source (`data`) |
|---|---|---|
| Purpose | Declares what to manage | Reads information about something that already exists |
| Recorded in state | Yes | Yes (a snapshot of the value that was read) |
| `apply` | Creates, changes, and deletes | Only reads. Changes nothing |
| Symbols in a plan | `+` `~` `-` `-/+` `+/-` | `<=` (only when the read is put off until `apply`) |
| Reference | `local_file.greeting` | `data.local_file.motd` |

In both cases, the provider decides the type (`local_file`, `random_pet`). The person writing the configuration chooses the name, so that it can be referred to within the configuration.

## The life of a resource

For each type of resource, the provider implements four operations: create, read, update, and delete. `terraform apply` calls those operations according to the plan.

A resource that is in the configuration but not in the state is created. A resource that is in both is read, and if it differs from the configuration, it is updated. When an attribute that cannot be updated changes, the resource is deleted and created again. A resource that is in the state but not in the configuration is deleted.

## Look up a provider's resources

What arguments and attributes a resource or data source has is written in the provider's documentation (the page for each provider on the Terraform Registry). For a provider you have already downloaded, you can also look it up locally. `terraform providers schema -json` outputs all of the provider's definitions as JSON. Narrowing it down with `jq` shows the attributes of `random_pet`.

```console
$ mkdir schema
$ cd schema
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
```

```console
$ terraform providers schema -json | jq -r '.provider_schemas["registry.terraform.io/hashicorp/random"].resource_schemas.random_pet.block.attributes | to_entries[] | "\(.key): \(.value.type), \(if .value.required then "required" elif .value.optional then "optional" else "computed" end)"'
id: string, computed
keepers: ["map","string"], optional
length: number, optional
prefix: string, optional
separator: string, optional
```

The attributes you can write as arguments are the `required` and `optional` ones, and a `computed` attribute is a value that the provider decides after creation. For `random_pet`, `keepers`, `length`, `prefix`, and `separator` are arguments, and `id` is decided after creation. There are also built-in resources that you can use without downloading a provider, such as `terraform_data`.
