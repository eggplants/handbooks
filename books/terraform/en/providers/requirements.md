# `required_providers`: declare the providers you need

`required_providers` in the `terraform` block declares the providers that this configuration needs. You write the source address and the range of versions you accept.

```console
$ mkdir requirements
$ cd requirements
```

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
    local = {
      source  = "hashicorp/local"
      version = ">= 2.9, < 3.0"
    }
  }
}
```

The keys `random` and `local` are **local names**. A local name is the name that refers to the provider within this configuration. The beginning of a resource type name (the `random` in `random_pet`) and the name of a `provider` block must match the local name. By convention, the local name is the same as the provider's type name.

`source` is the provider's source address. `version` is the range of versions to accept, written the way [Type constraints and version constraints](../expr/constraints.md) showed.

Since Terraform 1.17.0, you can write a variable with `const = true`, and a local value built only from such variables, in `source` and `version`. If you write an ordinary variable, you get the error `Only literal values and const variables can be evaluated during init.` For how to use `const`, see the module source page ([`source`: where a module comes from](../modules/source.md)).

## When you leave it out

A provider that you do not write in `required_providers` can still be used, because Terraform infers it from the resource type name. If you use `random_pet`, Terraform looks for `hashicorp/random` under the local name `random`.

```hcl
resource "random_pet" "name" {}
```

```console
$ terraform init -no-color | grep -E 'Finding|Installing|Installed'
- Finding latest version of hashicorp/random...
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (signed by HashiCorp)
```

Because we did not write `version`, `Finding latest version` is displayed and the newest version was selected. Only providers in the `hashicorp/` namespace, and the built-in `terraform` provider, are inferred. Providers from other publishers cannot be found unless you state `source` explicitly in `required_providers`.

It is better to write `required_providers`. Someone reading the configuration can check which providers it needs in the `terraform` block. If you set a version range, behavior does not suddenly change one day when a new major version is released.

## How the version is decided

`terraform init` picks the newest version that satisfies all the version constraints. When the configuration calls modules, it takes the `required_providers` inside the modules into account as well and picks a version that satisfies them all. If no such version exists, `init` fails with an error.

The selected version is recorded in `.terraform.lock.hcl`. The next `init` uses the recorded version. [The lock file and upgrades](lock.md) shows how to bring in a newer version.

## Forms of source addresses

| How you write it | Meaning |
|---|---|
| `hashicorp/random` | `random` in the `hashicorp` namespace of `registry.terraform.io` |
| `registry.terraform.io/hashicorp/random` | Same as above (the full form) |
| `example.com/acme/widget` | `acme/widget` on a different registry host (`example.com`) |

In the full form, the hostname comes first. You can run a registry with your own hostname. [The CLI configuration file](../appendix/cli-config.md) covers how to configure getting providers from a mirror inside your organization.
