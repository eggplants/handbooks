# `source`: where a module comes from

`source` in a `module` block decides where the module is fetched from. `terraform init` fetches the module from the place written there and puts it in `.terraform/modules/`. A module at a local path is not fetched; the files in their original place are used as they are.

## Kinds of sources

| Source | Example `source` |
|---|---|
| Local path | `./modules/greeting`, `../shared/network` |
| Terraform Registry | `hashicorp/subnets/cidr` |
| Private registry | `app.example.com/acme/network/aws` |
| GitHub | `github.com/hashicorp/example` |
| Git | `git::https://example.com/network.git?ref=v1.2.0` |
| HTTP URL | `https://example.com/network.zip` |
| S3, GCS | `s3::https://s3.amazonaws.com/bucket/network.zip` |

A local path starts with `./` or `../`. A path written without them is not read as a local path, and if it is not in one of the other forms in the table, it is an error.

The `version` argument works only for registry modules. For other sources, write the version inside `source` (for Git, specify a tag, branch, or commit with `?ref=`).

## Modules from the Terraform Registry

Write a registry module in the form `<namespace>/<name>/<provider>` and decide the version with `version`, written the same way as a provider version. `hashicorp/subnets/cidr` is a module that creates no resources and only calculates how to split a network range.

```console
$ mkdir registry
$ cd registry
```

```hcl
module "subnets" {
  source  = "hashicorp/subnets/cidr"
  version = "1.0.0"

  base_cidr_block = "10.0.0.0/16"
  networks = [
    { name = "public", new_bits = 8 },
    { name = "private", new_bits = 8 },
  ]
}

output "blocks" {
  value = module.subnets.network_cidr_blocks
}
```

```console
$ terraform init -no-color | sed -n '/Initializing modules/,/Initializing provider/p'
Initializing modules...
Downloading registry.terraform.io/hashicorp/subnets/cidr 1.0.0 for subnets...
- subnets in .terraform/modules/subnets

Initializing provider plugins...
$ terraform apply -auto-approve -no-color | sed -n '/^Outputs:/,$p'
Outputs:

blocks = tomap({
  "private" = "10.0.1.0/24"
  "public" = "10.0.0.0/24"
})
```

`Downloading registry.terraform.io/hashicorp/subnets/cidr 1.0.0` is the download. A downloaded module is placed in `.terraform/modules/`. The list of what was downloaded is in `.terraform/modules/modules.json`.

```console
$ jq -c '.Modules[] | select(.Key != "") | {Key, Source, Version}' .terraform/modules/modules.json
{"Key":"subnets","Source":"registry.terraform.io/hashicorp/subnets/cidr","Version":"1.0.0"}
```

A registry module runs code that a third party wrote, as it is. Before you use one, check its contents and the organization that publishes it.

## Modules from Git

When you use a Git repository as `source`, write `git::` followed by the repository URL. Specify a tag, branch, or commit with `?ref=`. To point to a directory inside the repository, write the path after the repository URL and before `?ref=`, joined to it with a double slash `//`.

Let's try it with a local Git repository. Prepare a repository and tag it `v1.0.0`.

```console
$ git -C /home/alice/work/modrepo log --oneline --decorate
12c220c (HEAD -> main, tag: v1.0.0) first version
```

```console
$ mkdir /home/alice/work/git-consumer
$ cd /home/alice/work/git-consumer
```

```hcl
module "greeting" {
  source = "git::file:///home/alice/work/modrepo?ref=v1.0.0"
  name   = "Terraform"
}

output "message" {
  value = module.greeting.message
}
```

```console
$ terraform init -no-color | sed -n '/Initializing modules/,/Initializing provider/p'
Initializing modules...
Downloading git::file:///home/alice/work/modrepo?ref=v1.0.0 for greeting...
- greeting in .terraform/modules/greeting

Initializing provider plugins...
$ terraform apply -auto-approve -no-color | sed -n '/^Outputs:/,$p'
Outputs:

message = "Hello from git, Terraform!"
```

On a real team, use `git::https://...` or `git::ssh://...` instead of `file://`. If you do not write `ref`, the tip of the repository's default branch is fetched. That makes the result unreproducible, so specify a tag or a commit.

When you rewrite the `ref` in `source`, run `terraform init` again. Tag the repository with a new tag and bring it in.

```console
$ sed -i 's/v1.0.0/v1.1.0/' main.tf
$ terraform init -no-color | sed -n '/Initializing modules/,/Initializing provider/p'
Initializing modules...
Downloading git::file:///home/alice/work/modrepo?ref=v1.1.0 for greeting...
- greeting in .terraform/modules/greeting

Initializing provider plugins...
$ terraform apply -auto-approve -no-color | sed -n '/^Outputs:/,$p'
Outputs:

message = "Hello again from git, Terraform!"
```

## Switch `source` with a `const` variable

You cannot write ordinary variables, or expressions that refer to the attributes of resources, in `source` and `version`, because the source must be decided at the stage where the configuration is loaded. However, a variable with `const = true`, and a local value built only from such variables, has a value known at that stage, so it can be used in `source` and `version` (`source` can also use things like `path.module`). This feature was added in Terraform 1.15.0. First, let's see what happens when you use a variable without `const`.

```console
$ cd ..
$ mkdir const
$ cd const
$ mkdir -p modules/casual modules/formal
$ echo 'output "text" { value = "hey" }' > modules/casual/main.tf
$ echo 'output "text" { value = "Good day" }' > modules/formal/main.tf
```

```hcl
variable "flavor" {
  type = string
}

module "greeting" {
  source = "./modules/${var.flavor}"
}

output "text" {
  value = module.greeting.text
}
```

```console
$ terraform init -var flavor=casual
Initializing the backend...

Initializing modules...
╷
│ Error: Unknown module source
│
│   on main.tf line 6, in module "greeting":
│    6:   source = "./modules/${var.flavor}"
│
│ Only literal values and const variables can be evaluated during init.
╵
```

Add `const = true` to the variable, and it can be used in `source`.

```hcl
variable "flavor" {
  type  = string
  const = true
}

module "greeting" {
  source = "./modules/${var.flavor}"
}

output "text" {
  value = module.greeting.text
}
```

The value of a `const` variable must be decided at the time of `terraform init`. `init` also receives values from `-var`, `-var-file`, and `terraform.tfvars`.

```console
$ terraform init -var flavor=casual -no-color | sed -n '/Initializing modules/,/Initializing provider/p'
Initializing modules...
- greeting in modules/casual

Initializing provider plugins...
$ terraform apply -auto-approve -var flavor=casual -no-color | sed -n '/^Outputs:/,$p'
Outputs:

text = "hey"
```

Change the value to switch to a different module. If you write it in `terraform.tfvars`, `init` and the `plan` and `apply` that follow use the same value.

```hcl
flavor = "formal"
```

```console
$ terraform init -no-color | sed -n '/Initializing modules/,/Initializing provider/p'
Initializing modules...
- greeting in modules/formal

Initializing provider plugins...
$ terraform apply -auto-approve -no-color | sed -n '/^Outputs:/,$p'
Outputs:

text = "Good day"
```

A `const` variable cannot be combined with `sensitive` or `ephemeral`.

```hcl
variable "flavor" {
  type      = string
  const     = true
  sensitive = true
}
```

```console
$ terraform validate -var flavor=casual
╷
│ Error: Const variable cannot be sensitive
│
│   on main.tf line 1:
│    1: variable "flavor" {
│
│ A variable that is marked as "const" cannot also be marked as "sensitive".
╵
```

Use `const` only when you want to make the choice of module or the version a variable. Because the value is decided at the time of `init`, the configuration becomes harder to read. Differences between environments are clearer when expressed with ordinary variables and a module's input variables.
