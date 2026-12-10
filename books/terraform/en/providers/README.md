# Providers

Terraform itself knows nothing about clouds or SaaS. How to call the APIs that create resources is known by plugins called **providers**. Terraform reads the configuration, resolves the dependencies, and asks a provider to "create this resource". The provider turns what it was asked into calls to the target service's API.

![init downloads the provider from the registry, places it in .terraform/providers/, and records it in the lock file. In plan and apply, Terraform starts that provider as a child process and sends it requests, and the provider calls the service's API](../images/provider-install.svg)

A provider is an executable separate from Terraform itself. Terraform starts the provider as a child process and sends requests over a communication channel. What a provider offers is resources, data sources, functions, ephemeral resources, actions, and more. The name of a resource type begins with the provider's name: `random_pet` is a resource of the `random` provider, and `local_file` is a resource of the `local` provider.

## Install a provider

`terraform init` downloads providers from the registry and places them in `.terraform/` in the working directory. Which providers are needed is written in `required_providers` in the configuration.

```console
$ mkdir providers
$ cd providers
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

resource "random_pet" "name" {}
```

```console
$ terraform init -no-color | sed -n '/Initializing provider/,/Terraform has been/p'
Initializing provider plugins...
- Finding hashicorp/random versions matching "~> 3.9"...
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (signed by HashiCorp)

Terraform has created a lock file .terraform.lock.hcl to record the provider
selections it made above. Include this file in your version control repository
so that Terraform can guarantee to make the same selections by default when
you run "terraform init" in the future.

Terraform has been successfully initialized!
```

`hashicorp/random` is the provider's **source address**. It has the form of the hostname of the registry to download from, the namespace, and the provider name, joined by slashes. If you omit the hostname, it becomes `registry.terraform.io`. `hashicorp/random` is shorthand for `registry.terraform.io/hashicorp/random`.

A downloaded provider is placed under `.terraform/providers/`, in a directory layout that follows its source address and version.

```console
$ find .terraform/providers -type f
.terraform/providers/registry.terraform.io/hashicorp/random/3.9.1/linux_amd64/terraform-provider-random_v3.9.1_x5
.terraform/providers/registry.terraform.io/hashicorp/random/3.9.1/linux_amd64/LICENSE.txt
$ ls -lh .terraform/providers/registry.terraform.io/hashicorp/random/*/linux_amd64
total 18M
-rw-r--r-- 1 alice alice 17K Dec  9 21:28 LICENSE.txt
-rwxr-xr-x 1 alice alice 18M Dec  9 21:28 terraform-provider-random_v3.9.1_x5
```

`terraform-provider-random_v3.9.1_x5` is the provider's executable. At `terraform apply`, Terraform starts this file.

You can check which provider versions you are using with `terraform version`, and which providers the configuration needs with `terraform providers`.

```console
$ terraform version
Terraform v1.17.3
on linux_amd64
+ provider registry.terraform.io/hashicorp/random v3.9.1
$ terraform providers

Providers required by configuration:
.
└── provider[registry.terraform.io/hashicorp/random] ~> 3.9
```

`terraform providers` shows the providers that the configuration needs, as a tree per module. If you use modules, the requirements of child modules are listed here too ([Modules](../modules/README.md)).

## Configure a provider

Settings that belong to each provider, such as credentials and regions, are written in a `provider` block. The arguments of a `provider` block differ by provider. The providers used in this book work without configuration, so we do not write any here.

When you want to use several configurations of the same provider, add `alias`. A resource picks the configuration to use with the `provider` meta-argument. This is used, for example, to create resources from the same configuration in two environments in different regions.

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
  }
}

provider "random" {}

provider "random" {
  alias = "second"
}

resource "random_pet" "first" {}

resource "random_pet" "other" {
  provider = random.second
}
```

```console
$ terraform plan -no-color | grep -E '^  # |^Plan:'
  # random_pet.first will be created
  # random_pet.other will be created
Plan: 2 to add, 0 to change, 0 to destroy.
```

A configuration without `alias` becomes that provider's default configuration. Only the resource that writes `provider = random.second` uses the aliased configuration.

[`module`: package a configuration into reusable parts](../modules/module.md) shows how to pass an aliased configuration to the resources inside a module.

## Where to find providers

The list of providers and their documentation is in the Terraform Registry (`registry.terraform.io`). The namespace in the source address identifies the publisher. `hashicorp/` is for providers that HashiCorp maintains. Providers published by other organizations and communities can be obtained from the same registry.

A provider runs on your machine as an executable. When you use one from a publisher that is not official, check the publisher and what has been published before you use it.
