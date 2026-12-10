# What `terraform` is

`terraform` is a command-line tool that takes a declaration of your infrastructure in files, computes the difference from what actually exists, and runs the operations that close the gap. It can manage not only cloud resources such as servers and networks but anything you can operate through an API or a file, such as DNS records or configuration files. To keep the examples reproducible anywhere, this book uses things that stay on your machine, such as local files, random values, and timestamps.

## Developer and license

Development takes place at [`hashicorp/terraform`](https://github.com/hashicorp/terraform). It is written in Go and distributed as a single executable.

The license is the Business Source License 1.1 (BUSL-1.1). Versions up to 1.5 were distributed under the Mozilla Public License 2.0, and the license changed to BUSL starting with 1.6.0 (released on October 4, 2023). The licensor named in `LICENSE` is International Business Machines Corporation (IBM).

BUSL allows you to copy, modify, and redistribute the work and to use it for non-production purposes, and the "Additional Use Grant" in `LICENSE` also allows production use. It does not allow offering a paid product that significantly overlaps with the paid edition of Terraform to third parties, whether hosted or embedded. A product that is not offered on a paid basis does not count as competing. The same `LICENSE` also states that hosting or using Terraform for internal purposes within an organization does not count as competing. Here the organization includes all of its affiliates under common control. Each version converts to MPL 2.0 four years after its release. To see whether a particular case meets the terms, check `LICENSE` and the FAQ it points to (<https://www.hashicorp.com/license-faq>).

There is also a separate project, [OpenTofu](https://github.com/opentofu/opentofu), developed under MPL-2.0. Its configuration syntax and commands are close to Terraform's, but it is separate software, so this book covers Terraform only.

## Three components

It helps to think of Terraform as three components.

![The flow in which a configuration written in the configuration language is turned into a plan by the core, and the providers apply it to the outside world](../images/core-providers.svg)

- Configuration language: You write it in `*.tf` files in HCL (HashiCorp Configuration Language). It says what to create, with what values, and how things refer to one another.
- Core: The `terraform` executable itself. It reads the configuration and state, builds a dependency graph from the references, makes the plan, and runs the operations in order. The core has no knowledge of individual services such as AWS or Docker.
- Providers: Separate executables that call the APIs of individual services. They talk to the core over gRPC and turn requests such as "create this resource" and "read this resource" into API calls to the service.

Because the core and the providers are separate, supporting a new service does not require replacing `terraform` itself. `terraform init` downloads providers from a distribution source such as the [Terraform Registry](https://registry.terraform.io) and places them in `.terraform/` in the working directory. The examples in this book use the `local`, `random`, `null`, `time`, `tls`, `http`, `external`, and `archive` providers that HashiCorp distributes, and the built-in `terraform_data`, which needs no provider download. None of them requires a cloud account.

## Write a configuration and look at the plan

Let's look at the plan for a minimal configuration. The following `main.tf` declares one resource, `terraform_data`.

```hcl
resource "terraform_data" "greeting" {
  input = "Hello, Terraform"
}
```

After initializing the working directory with `terraform init`, run `terraform plan`.

```console
$ terraform plan

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  + create

Terraform will perform the following actions:

  # terraform_data.greeting will be created
  + resource "terraform_data" "greeting" {
      + id     = (known after apply)
      + input  = "Hello, Terraform"
      + output = (known after apply)
    }

Plan: 1 to add, 0 to change, 0 to destroy.

───────────────────────────────────────────────────────────────────────────────

Note: You didn't use the -out option to save this plan, so Terraform can't
guarantee to take exactly these actions if you run "terraform apply" now.
```

The line `# terraform_data.greeting will be created` shows that this resource will be created. The leading `+` stands for creation. `id` and `output` are items whose values are decided after creation, and they appear as `(known after apply)`. The line `Plan: 1 to add, 0 to change, 0 to destroy.` at the end of the plan is the summary of the plan. Nothing has been created at this point. `terraform plan` only displays the plan and makes no actual change.

[Basic usage](../basics/README.md) covers how to read a plan, and `terraform apply`, which applies it for real, in turn.
