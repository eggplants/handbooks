# Switch values per environment

You sometimes want to use the same setup many times with different values, as in development, staging, and production. If the only difference is in the values, you can keep one configuration and move the per-environment values outside it. Keep the state for each environment in a separate place, though. If the state is shared, an `apply` in development changes production's resources.

There are three ways to separate environments.

| How to separate | Configuration | State | Suited to |
|---|---|---|---|
| Switch the variable file and the backend settings | One | Separate per environment | The setup is the same and only the values differ |
| Make a directory per environment | Separate per environment (the common parts become a module) | Separate per environment | You want to change the setup or permissions per environment |
| Use workspaces | One | Separate within the same backend | Making short-lived copies |

We looked at where the third fits in [`workspace`: separate state for the same configuration](../state/workspace.md). Here we try the first and the second.

## Switch the variable file and the backend settings

There is one configuration, and the differences between environments go into two kinds of files.

- `envs/ENVIRONMENT.tfvars`: variable values
- `envs/ENVIRONMENT.backend.hcl`: backend settings

In the `terraform` block, write only the backend's type and leave its body empty (a partial configuration). Pass the body with `-backend-config` at `terraform init`.

```console
$ mkdir env-demo
$ cd env-demo
$ mkdir envs
```

```hcl
terraform {
  backend "local" {}
}

variable "env" {
  type = string
}

variable "size" {
  type = number
}

resource "terraform_data" "app" {
  input = "${var.env}: size ${var.size}"
}

output "app" {
  value = terraform_data.app.output
}
```

```hcl
env  = "dev"
size = 1
```

```hcl
path = "state/dev.tfstate"
```

```hcl
env  = "prod"
size = 3
```

```hcl
path = "state/prod.tfstate"
```

First, we create the development environment.

```console
$ terraform init -backend-config=envs/dev.backend.hcl -no-color | grep -A1 'Successfully configured'
Successfully configured the backend "local"! Terraform will automatically
use this backend unless the backend configuration changes.
$ terraform apply -var-file=envs/dev.tfvars -auto-approve -no-color | grep -E 'Apply complete|^app ='
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
app = "dev: size 1"
```

Next, we switch to the production environment. What happens if we forget to run `init` again here and pass only the production variable file?

```console
$ terraform plan -var-file=envs/prod.tfvars -no-color | sed -n '/Terraform will perform/,/^Plan:/p'
Terraform will perform the following actions:

  # terraform_data.app will be updated in-place
  ~ resource "terraform_data" "app" {
        id     = "b4e6f8c6-f4ea-b352-c1b4-ca569b2bb5ba"
      ~ input  = "dev: size 1" -> "prod: size 3"
      ~ output = "dev: size 1" -> (known after apply)
    }

Plan: 0 to add, 1 to change, 0 to destroy.
```

The backend is still the development one. The plan became one that rewrites the resource in development's state with production's values. If we had applied it, the development environment would have been overwritten with production's values.

To switch correctly, change the backend settings to production's and run `init` again. `-reconfigure` ignores the saved backend settings and initializes the backend again.

```console
$ terraform init -reconfigure -backend-config=envs/prod.backend.hcl -no-color | grep -A1 'Successfully configured'
Successfully configured the backend "local"! Terraform will automatically
use this backend unless the backend configuration changes.
$ terraform apply -var-file=envs/prod.tfvars -auto-approve -no-color | grep -E 'Apply complete|^app ='
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
app = "prod: size 3"
```

The state went into a separate file for each environment.

```console
$ ls state
dev.tfstate  prod.tfstate
```

### Prevent mix-ups

The weak point of this approach is that a person chooses the combination of backend and variable file. As we saw above, Terraform does not stop you even when you get the combination wrong.

If you prepare a small script that chooses both at once, mix-ups are less likely.

```sh
#!/bin/sh
# Usage: sh tf.sh ENVIRONMENT plan|apply|destroy [OPTIONS]
set -eu

env=$1
cmd=$2
shift 2

terraform init -reconfigure -input=false -no-color \
  -backend-config="envs/${env}.backend.hcl" > /dev/null
exec terraform "$cmd" -var-file="envs/${env}.tfvars" "$@"
```

```console
$ sh tf.sh dev plan -no-color | grep -E 'No changes|Plan:'
No changes. Your infrastructure matches the configuration.
$ sh tf.sh prod plan -no-color | grep -E 'No changes|Plan:'
No changes. Your infrastructure matches the configuration.
```

Just by writing the environment name once, the backend and the variable file both belong to the same environment.

## Make a directory per environment

If you want to change the setup or permissions per environment, separate the directories. Make the common parts a module.

```console
$ cd ..
$ mkdir dirs-demo
$ cd dirs-demo
$ mkdir -p modules/app envs/dev envs/prod
```

```hcl
variable "size" {
  type = number
}

resource "terraform_data" "app" {
  input = "size ${var.size}"
}

output "app" {
  value = terraform_data.app.output
}
```

```hcl
terraform {
  backend "local" {
    path = "dev.tfstate"
  }
}

module "app" {
  source = "../../modules/app"
  size   = 1
}

output "app" {
  value = module.app.app
}
```

```hcl
terraform {
  backend "local" {
    path = "prod.tfstate"
  }
}

module "app" {
  source = "../../modules/app"
  size   = 3
}

output "app" {
  value = module.app.app
}
```

```console
$ find . -type f | sort
./envs/dev/main.tf
./envs/prod/main.tf
./modules/app/main.tf
```

Go into an environment's directory and run from there.

```console
$ cd envs/dev
$ terraform init -no-color | grep -E 'Initializing modules|Terraform has been'
Initializing modules...
Terraform has been successfully initialized!
$ terraform apply -auto-approve -no-color | grep -E 'Apply complete|^app ='
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
app = "size 1"
```

The steps are the same in `envs/prod`.

```console
$ cd ../prod
$ terraform init -no-color | grep -E 'Initializing modules|Terraform has been'
Initializing modules...
Terraform has been successfully initialized!
$ terraform apply -auto-approve -no-color | grep -E 'Apply complete|^app ='
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
app = "size 3"
```

When you separate the directories, `.terraform/`, the lock file, and the state are separate for each environment. You can use different backend credentials for each environment too. Unless you enter the production directory, production does not change. In return, the `terraform` block and the provider settings are duplicated as many times as there are environments.

With any of the approaches, what you want to separate per environment is, in addition to the values and the state, the backend credentials. If the people who work on development do not hold credentials that can write to production's state, production does not change even when a mix-up happens.
