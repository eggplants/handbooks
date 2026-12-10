# `workspace`: separate state for the same configuration

A **workspace** is the mechanism that lets one backend hold several states made from the same configuration. A workspace has a name, and each name has its own separate state. A workspace called `default` exists from the start, and all the examples so far used `default`.

## Create a workspace

In the configuration, `terraform.workspace` gives the name of the workspace currently selected. Put this name into a resource's attributes to create differences between workspaces.

```console
$ mkdir workspace-demo
$ cd workspace-demo
```

```hcl
resource "terraform_data" "app" {
  input = "app-${terraform.workspace}"
}

output "name" {
  value = terraform_data.app.output
}
```

This configuration has already been applied to the `default` workspace with `terraform init` and `terraform apply`. Check the current workspace and the output value.

```console
$ terraform workspace show
default
$ terraform output name
"app-default"
```

When you create a new workspace, you are switched to it right away. The state of a new workspace is normally empty (with `-state=FILE`, you can copy the state in an existing state file into the new workspace).

```console
$ terraform workspace new staging
Created and switched to workspace "staging"!

You're now on a new, empty workspace. Workspaces isolate their state,
so if you run "terraform plan" Terraform will not see any existing state
for this configuration.
$ terraform plan -no-color | grep -E '^Plan:'
Plan: 1 to add, 0 to change, 0 to destroy.
```

The resource we created in `default` does not exist in `staging`, so `plan` shows a plan to create it anew. If you `apply`, the resource is created in the state of `staging`.

```console
$ terraform apply -auto-approve -no-color | grep -E 'Apply complete'
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
$ terraform output name
"app-staging"
```

These commands list workspaces and switch between them. The selected workspace is marked with `*`.

```console
$ terraform workspace list
  default
* staging
$ terraform workspace select default
Switched to workspace "default".
$ terraform output name
"app-default"
```

Back in `default`, the state of `default` is used, and the output value returned to `app-default`. To get the list in a machine-readable form, add `-json`.

```console
$ terraform workspace list -json
{
  "format_version": "1.0",
  "workspaces": [
    {
      "name": "default",
      "is_current": true
    },
    {
      "name": "staging"
    }
  ],
  "diagnostics": []
}
```

## Where the state is stored

The backend decides where the state of each workspace is stored. With the `local` backend, `default` is in `terraform.tfstate`, and other workspaces are in `terraform.tfstate.d/<name>/terraform.tfstate`.

```console
$ find . -name 'terraform.tfstate' | sort
./terraform.tfstate
./terraform.tfstate.d/staging/terraform.tfstate
```

In backends such as `pg` and `s3`, the state goes into the backend under each workspace name (the `name` column of the `states` table we saw in [`backend`: change where state is stored](backend.md) holds the workspace names).

## Delete a workspace

To delete a workspace, switch to another workspace and then run `workspace delete`. By default, a workspace whose state still holds resources cannot be deleted, because deleting the state with resources remaining would leave the real things behind, unmanaged. With `-force` it can be deleted, but the real things remain. The `default` workspace and the workspace you have selected cannot be deleted even with `-force`.

```console
$ terraform workspace delete staging
╷
│ Error: Workspace is not empty
│
│ Workspace "staging" is currently tracking the following resource instances:
│   - terraform_data.app
│
│ Deleting this workspace would cause Terraform to lose track of any associated
│ remote objects, which would then require you to delete them manually outside
│ of Terraform. You should destroy these objects with Terraform before deleting
│ the workspace.
│
│ If you want to delete this workspace anyway, and have Terraform forget about
│ these managed objects, use the -force option to disable this safety check.
╵
```

First delete that workspace's resources with `terraform destroy`, and then delete the workspace.

```console
$ terraform workspace select staging
Switched to workspace "staging".
$ terraform destroy -auto-approve -no-color | grep -E 'Destroy complete'
Destroy complete! Resources: 1 destroyed.
$ terraform workspace select default
Switched to workspace "default".
$ terraform workspace delete staging
Deleted workspace "staging"!
```

## When to use workspaces

A workspace only separates state. The configuration, the backend credentials, and the access control are shared. All workspaces run on the same backend with the same permissions.

For that reason, using workspaces alone to separate **environments that must be isolated**, such as production and development, is not a good fit. Someone running the development configuration can select the production workspace and run it with the same permissions. Separating the working directory, backend, and credentials per environment separates them more safely ([Switch values per environment](../recipes/environments.md)).

Workspaces suit short-lived copies of the same setup. An example is spinning up a test environment for each branch temporarily and deleting it when you are done.
