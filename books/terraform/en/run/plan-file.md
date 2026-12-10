# `-out`: save a plan and apply it

Sometimes you want to separate the run that makes the plan from the run that applies it. An example is reviewing a plan in CI and applying only what was approved. If you simply run `terraform apply` in a separate run, the plan is made again. If the configuration or the real things changed in between, what gets applied can differ from the plan that was reviewed. If you save the plan to a file and apply that file, exactly what was reviewed is applied.

![plan -out saves the plan to a file, and apply reads that file and applies it. The contents of the plan do not change between the two runs](../images/plan-file.svg)

## Save and apply

Save a plan with `terraform plan -out=FILE`.

```console
$ mkdir planfile-demo
$ cd planfile-demo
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

variable "token" {
  type      = string
  sensitive = true
}

resource "random_pet" "a" {}

resource "terraform_data" "b" {
  input = var.token
}

output "pet" {
  value = random_pet.a.id
}
```

`token` is a sensitive variable. We pass its value through an environment variable.

```console
$ export TF_VAR_token=hunter2
$ terraform plan -out=tfplan -no-color | tail -5

Saved the plan to: tfplan

To perform exactly these actions, run the following command to apply:
    terraform apply "tfplan"
```

At the end of the plan, it prints that the plan was saved and the command to apply it. To apply a saved plan, run `terraform apply FILE`.

```console
$ terraform apply tfplan -no-color
terraform_data.b: Creating...
terraform_data.b: Creation complete after 0s [id=659b9d87-ad57-975e-6512-23197c5d39f7]
random_pet.a: Creating...
random_pet.a: Creation complete after 0s [id=hot-hamster]

Apply complete! Resources: 2 added, 0 changed, 0 destroyed.

Outputs:

pet = "hot-hamster"
```

No confirmation question appeared. A saved plan is treated as already reviewed and is applied as it is. You do not need `-auto-approve`.

## Read the contents of a plan file

A plan file is not in a format that people can read. Read its contents with `terraform show`. Once the apply is done there are no differences, so first remove what was created with `terraform destroy -auto-approve`, then save a plan again.

```console
$ terraform plan -out=tfplan -no-color > /dev/null
$ terraform show -no-color tfplan | head -12

Terraform used the selected providers to generate the following execution
plan. Resource actions are indicated with the following symbols:
  + create

Terraform will perform the following actions:

  # random_pet.a will be created
  + resource "random_pet" "a" {
      + id        = (known after apply)
      + length    = 2
      + separator = "-"
```

To get it in a machine-readable form, add `-json` ([`-json`: machine-readable output](json.md)).

```console
$ terraform show -json tfplan | jq -c '.resource_changes[] | {address, actions: .change.actions}'
{"address":"random_pet.a","actions":["create"]}
{"address":"terraform_data.b","actions":["create"]}
```

## A plan file contains secrets

A plan file is actually a zip.

```console
$ unzip -l tfplan
Archive:  tfplan
  Length      Date    Time    Name
---------  ---------- -----   ----
      453  2026-12-09 21:58   tfplan
      181  2026-12-09 21:58   tfstate
      145  2026-12-09 21:58   tfstate-prev
      313  2026-12-09 21:58   tfconfig/m-/main.tf
       41  2026-12-09 21:58   tfconfig/modules.json
     1258  2026-12-09 21:58   .terraform.lock.hcl
---------                     -------
     2391                     6 files
```

`tfplan` is the plan itself. The state the plan was based on (`tfstate`), a copy of the configuration (`tfconfig/`), and the lock file are in there too.

The value `hunter2` that we passed to the sensitive variable `token` is in the plan file, as it is.

```console
$ mkdir unpacked
$ unzip -q tfplan -d unpacked
$ grep -rl hunter2 unpacked
unpacked/tfplan
```

`terraform show -json` also prints the variable's value as it is.

```console
$ terraform show -json tfplan | jq -c '.variables'
{"token":{"value":"hunter2"}}
```

What `sensitive = true` hides is the display on the screen in `plan` and `apply`. Plan files and the output of `show -json` contain the value. When you store one as a CI artifact, treat the permissions on where it is stored the same way as for state files.

## A stale plan cannot be applied

If the state changes after you save a plan, that plan can no longer be applied, because the state the plan assumed and the current state no longer match.

```console
$ terraform plan -out=stale.tfplan -no-color > /dev/null
$ terraform apply -auto-approve -no-color > /dev/null
```

After saving `stale.tfplan`, we changed the state with another `apply`. Now apply this plan.

```console
$ terraform apply stale.tfplan -no-color

Error: Saved plan is stale

The given plan file can no longer be applied because the state was changed by
another operation after the plan was created.
```

It stops with the error `Saved plan is stale`. Make the plan again and review it again.

## You can save a destroy plan too

`-destroy` and `-out` can be combined.

```console
$ terraform plan -destroy -out=destroy.tfplan -no-color | tail -4
Saved the plan to: destroy.tfplan

To perform exactly these actions, run the following command to apply:
    terraform apply "destroy.tfplan"
$ terraform apply destroy.tfplan -no-color | tail -3
random_pet.a: Destruction complete after 0s

Apply complete! Resources: 0 added, 0 changed, 2 destroyed.
```
