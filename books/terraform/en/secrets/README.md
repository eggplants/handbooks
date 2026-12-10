# Handling sensitive information

Passwords, tokens, private keys. Among the values a configuration handles, some must never leak. Terraform has several mechanisms for protecting sensitive information, and each protects a different range. Let's check, with real runs, where sensitive information stays, what protects it, and what does not.

## Where sensitive information stays

`sensitive = true` was a mark for keeping a value off the screen ([`validation` / `sensitive` / `nullable`: set conditions on input](../values/validation.md)). The value itself is written to the state file in plaintext. We check this with the `random_password` resource, which generates a password.

```console
$ mkdir stored
$ cd stored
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

resource "random_password" "db" {
  length = 16
}
```

```console
$ terraform apply -auto-approve -no-color | grep -E 'result|Apply complete'
      + result      = (sensitive value)
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
```

`result` is displayed as `(sensitive value)` and is not visible on the screen. If you look in the state file, the value is there.

```console
$ jq -r '.resources[0].instances[0].attributes.result' terraform.tfstate
8EkN8:<<&xy)K<{f
```

The value that `random_password` generated is readable as it is. Anyone who gets hold of the state file can read this value. Sensitive information stays in these places.

| Place | What stays |
|---|---|
| State file | Resource attributes (plaintext even when `sensitive`) |
| Plan file (`terraform plan -out`) | Values contained in the plan |
| `terraform output -json`, `terraform show -json` | Values from the state |
| `.terraform/terraform.tfstate` | Backend arguments passed with `-backend-config` (connection string, password) |
| Logs (`TF_LOG`) | Arguments of the command that ran (the `-var` values) |
| Shell history, process list | Values passed with `-var` |

Treat the state file as something that contains sensitive information, and protect it with access restrictions and encryption on where it is stored ([`backend`: change where state is stored](../state/backend.md)). Write `*.tfstate` and `*.tfstate.*` in `.gitignore` so they stay out of version control.

### Backend connection information

`terraform init` saves the backend configuration in `.terraform/terraform.tfstate` in the working directory. Values passed with `-backend-config` go there too. We check this with the connection string of the `pg` backend. The target is the same test database as in [`backend`: change where state is stored](../state/backend.md).

```console
$ cd ..
$ mkdir backend-secret
$ cd backend-secret
```

```hcl
terraform {
  backend "pg" {}
}
```

```console
$ terraform init -no-color -backend-config="conn_str=postgres://alice:example@localhost:55432/terraform?sslmode=disable" -backend-config=schema_name=secret_demo | grep 'Successfully configured'
Successfully configured the backend "pg"! Terraform will automatically
$ grep conn_str .terraform/terraform.tfstate
      "conn_str": "postgres://alice:example@localhost:55432/terraform?sslmode=disable",
```

The connection string, password included, was saved in plaintext. In a CI that includes `.terraform/` in its cache or artifacts, this value travels with it.

Some backend arguments can be read from environment variables. For the `pg` backend, `conn_str` is `PG_CONN_STR` and `schema_name` is `PG_SCHEMA_NAME`. When you pass them through environment variables, the saved value is `null`.

```console
$ rm -r .terraform
$ export PG_CONN_STR=postgres://alice:example@localhost:55432/terraform?sslmode=disable
$ export PG_SCHEMA_NAME=secret_demo
$ terraform init -no-color | grep 'Successfully configured'
Successfully configured the backend "pg"! Terraform will automatically
$ grep conn_str .terraform/terraform.tfstate
      "conn_str": null,
```

The password does not stay in `.terraform/` either. However, you need these environment variables every time you run a `terraform` command.

[Environment variables](../appendix/env.md) checks what stays in logs (`TF_LOG`).

## Keep it out of the state: ephemeral values

Another way to protect sensitive information is to keep it out of both the state and the plan. Terraform has three mechanisms for this.

- `ephemeral` blocks (ephemeral resources). They produce values that exist only during `plan` and `apply`.
- Write-only attributes. They pass a value to a resource but are not recorded in the state. By convention, providers end their names in `_wo`.
- Input variables and child-module output values with `ephemeral = true`.

Ephemeral values can be used in only a few places. You can pass them only where they do not stay in the state, such as write-only attributes and the configuration of other ephemeral resources.

We check this with the `tls` provider. We create a private key with an ephemeral resource and pass it to the creation of a certificate through a write-only attribute.

```console
$ cd ..
$ mkdir ephemeral
$ cd ephemeral
```

```hcl
terraform {
  required_providers {
    tls = {
      source  = "hashicorp/tls"
      version = "~> 4.4"
    }
  }
}

ephemeral "tls_private_key" "key" {
  algorithm   = "ECDSA"
  ecdsa_curve = "P256"
}

resource "tls_self_signed_cert" "cert" {
  private_key_pem_wo         = ephemeral.tls_private_key.key.private_key_pem
  private_key_pem_wo_version = 1

  subject {
    common_name = "example.test"
  }

  validity_period_hours = 24
  allowed_uses          = ["server_auth"]
}
```

`ephemeral "tls_private_key" "key"` is the ephemeral resource. You refer to it as `ephemeral.tls_private_key.key`. `private_key_pem_wo` of `tls_self_signed_cert` is the write-only attribute, and it can receive an ephemeral value.

```console
$ terraform apply -auto-approve -no-color | grep -E 'Creat|Apply complete'
tls_self_signed_cert.cert: Creating...
tls_self_signed_cert.cert: Creation complete after 0s [id=308622269901153250267523606055497688163]
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
```

Let's check whether the private key remains in the state file.

```console
$ grep -c 'PRIVATE KEY' terraform.tfstate
0
```

The `0` means the private key is not written in the state file. If you do the same with `tls_private_key`, which is not an ephemeral resource, the private key stays in the state. Here we apply the following configuration with `terraform init` and `terraform apply` and then check.

```console
$ cd ..
$ mkdir stored-key
$ cd stored-key
```

```hcl
terraform {
  required_providers {
    tls = {
      source  = "hashicorp/tls"
      version = "~> 4.4"
    }
  }
}

resource "tls_private_key" "key" {
  algorithm   = "ECDSA"
  ecdsa_curve = "P256"
}
```

```console
$ grep -c 'PRIVATE KEY' terraform.tfstate
3
```

## Rules for using ephemeral values

Ephemeral values can be passed only to places where they do not stay in the state. Trying to pass one to a place where it would stay is an error.

```console
$ cd ..
$ mkdir misuse
$ cd misuse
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

ephemeral "random_password" "db" {
  length = 16
}

resource "terraform_data" "x" {
  input = ephemeral.random_password.db.result
}
```

```console
$ terraform plan
╷
│ Error: Invalid use of ephemeral value
│
│   with terraform_data.x,
│   on main.tf line 15, in resource "terraform_data" "x":
│   15:   input = ephemeral.random_password.db.result
│
│ Ephemeral values are not valid for "input", because it is not a write-only
│ attribute and must be persisted to state.
╵
```

`input` of `terraform_data` is an attribute that records its value in the state, so it cannot receive an ephemeral value.

Because the value of a write-only attribute is not kept in the state, Terraform cannot detect that it has changed later. When you want to update the value, raise the number in the paired attribute (by convention its name ends in `_wo_version`; in the earlier example, `private_key_pem_wo_version`). Terraform sees the number change and decides that an update is needed.

You can also set `ephemeral = true` on an input variable. Its value is written to neither the state nor the plan. Where it can be passed follows the same rules as for ephemeral resources.

```hcl
variable "api_token" {
  type      = string
  ephemeral = true
}
```

You can set `ephemeral = true` on an output value of a child module too. You cannot set it on an output value of the root module.

## Choosing how to protect

| What you want to protect | What to use |
|---|---|
| You do not want the value to appear on screen | `sensitive = true` |
| You want to protect the value even if the state file is read | Encryption and access restrictions on where the state is stored |
| You do not want the value to stay in the state or the plan | `ephemeral` and write-only attributes |
| You do not want to write the value in configuration files | Environment variables, or an ephemeral resource for secrets management |

Write-only attributes and ephemeral resources need support from the provider. Check the provider's documentation to see whether you can use them. For a value you pass to a resource that does not support them, hiding it from the screen with `sensitive` is not enough: you also have to protect where the state is stored.
