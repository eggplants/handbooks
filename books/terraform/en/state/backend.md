# `backend`: change where state is stored

A **backend** decides where the state is stored and how operations on the state (reading, writing, locking) work. The default is `local`, which writes to a file in the working directory. When you share state in a team, you put it where everyone can read and write it.

You write a backend in a `backend` block inside the `terraform` block. The label is the type of the backend. You can write only one in a configuration.

## Main backends

| Type | Where the state is stored | Locking |
|---|---|---|
| `local` | A local file | Yes (file locking) |
| `s3` | Amazon S3 | When `use_lockfile = true` (`dynamodb_table` also works, but is deprecated) |
| `gcs` | Google Cloud Storage | Yes |
| `azurerm` | Azure Blob Storage | Yes |
| `pg` | PostgreSQL | Yes |
| `http` | An HTTP server (REST) | When `lock_address` and `unlock_address` are set |
| `kubernetes` | A Kubernetes Secret | Yes |
| `consul` | The KV store of Consul | Yes |
| `remote` | HCP Terraform, Terraform Enterprise | Yes |

Backends that use a cloud provider's storage, such as `s3`, `gcs`, and `azurerm`, are the ones teams most often use. There are also `cos`, `oss`, `oci`, and `inmem`. `inmem` is for testing and keeps the state only inside the process. HCP Terraform and Terraform Enterprise can also be connected with a `cloud` block inside the `terraform` block instead of a `backend` block (you cannot write `backend "cloud"`). The examples use `local` and `pg`, which can run locally.

## `local`: change the file location

The `local` backend lets you set the location of the state file with `path`.

```console
$ mkdir backend-local
$ cd backend-local
```

```hcl
terraform {
  backend "local" {
    path = "states/dev.tfstate"
  }
}

resource "terraform_data" "demo" {
  input = "hello"
}
```

```console
$ terraform init -no-color | sed -n '/Initializing the backend/,/Terraform has been/p'
Initializing the backend...

Successfully configured the backend "local"! Terraform will automatically
use this backend unless the backend configuration changes.

Initializing provider plugins...
- terraform.io/builtin/terraform is built in to Terraform

Terraform has been successfully initialized!
$ terraform apply -auto-approve -no-color | grep -E 'Apply complete'
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
$ ls states
dev.tfstate
```

`terraform.tfstate` was not created, and the state was written to `states/dev.tfstate`.

You cannot use variables or local values (`local`) in the backend configuration. `const` variables cannot be used either. Pass values that differ by environment through partial configuration, which we look at next.

## `pg`: store state in PostgreSQL

The `pg` backend writes the state to a PostgreSQL table. You specify the connection string with `conn_str`. This example connects to a local test database.

Pass credentials with `-backend-config` of `terraform init` instead of writing them in a configuration file. The `backend` block does not have to contain any arguments; `init` receives the missing ones. This is called **partial configuration**. However, values passed with `-backend-config` are also saved in plaintext in `.terraform/`. [Handling sensitive information](../secrets/README.md) shows how to pass them through environment variables.

```console
$ cd ..
$ mkdir backend-pg
$ cd backend-pg
```

First, create local state without specifying a backend.

```hcl
resource "terraform_data" "demo" {
  input = "hello"
}
```

```console
$ terraform apply -auto-approve -no-color | grep -E 'Apply complete'
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
$ ls
main.tf  terraform.tfstate
```

Add the `pg` backend to the configuration and move the state.

```hcl
terraform {
  backend "pg" {}
}

resource "terraform_data" "demo" {
  input = "hello"
}
```

Pass the connection target to `terraform init` with `-backend-config`. Because the backend changed, `init` asks whether to move the existing state to the new backend. Answer `yes`.

```console
$ terraform init -backend-config="conn_str=postgres://alice:example@localhost:55432/terraform?sslmode=disable" -no-color
Initializing the backend...
Do you want to copy existing state to the new backend?
  Pre-existing state was found while migrating the previous "local" backend to the
  newly configured "pg" backend. No existing state was found in the newly
  configured "pg" backend. Do you want to copy this state to the new "pg"
  backend? Enter "yes" to copy and "no" to start with an empty state.

  Enter a value: yes


Successfully configured the backend "pg"! Terraform will automatically
use this backend unless the backend configuration changes.

Initializing provider plugins...
- terraform.io/builtin/terraform is built in to Terraform

Terraform has been successfully initialized!

You may now begin working with Terraform. Try running "terraform plan" to see
any changes that are required for your infrastructure. All Terraform commands
should now work.

If you ever set or change modules or backend configuration for Terraform,
rerun this command to reinitialize your working directory. If you forget, other
commands will detect it and remind you to do so if necessary.
```

The state moved to PostgreSQL. Let's check the size (in bytes) of the local `terraform.tfstate`.

```console
$ wc -c terraform.tfstate
0 terraform.tfstate
```

The local `terraform.tfstate` became an empty file. From now on, `terraform` commands read the state from the new backend.

```console
$ terraform state list
terraform_data.demo
$ terraform plan -no-color | grep 'No changes'
No changes. Your infrastructure matches the configuration.
```

Looking at the database, the state is in the `states` table as JSON.

```console
$ psql "postgres://alice:example@localhost:55432/terraform?sslmode=disable" -c "select name, length(data) as bytes from terraform_remote_state.states"
  name   | bytes
---------+-------
 default |   862
(1 row)
```

The `default` in `name` is the name of a workspace ([`workspace`: separate state for the same configuration](workspace.md)).

## When you change the configuration

When you change the `backend` configuration, run `terraform init` again. `init` notices the change and has you choose between moving the state to the new location and switching only the configuration without moving it.

| Option | What it does |
|---|---|
| `-migrate-state` | Moves the state to the new backend |
| `-reconfigure` | Switches only the backend configuration, without moving the state |
| `-backend-config=...` | Passes backend arguments on the command line. You can also point to a file |
| `-backend=false` | Skips initializing the backend |

`-backend-config` is for passing values that differ by environment (bucket names, connection targets) or values you do not want to write in the configuration file. You can also point to a file that contains `name = value` lines, as in `-backend-config=prod.hcl`.

When you put the state in a remote backend, only people with access to the backend can read it. Assume the state contains sensitive information, and set up access restrictions and encryption on the backend side ([Handling sensitive information](../secrets/README.md)).
