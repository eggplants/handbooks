# State

Terraform cannot tell what has been created just by reading the configuration files. Even if the configuration says `resource "random_pet" "name"`, it does not say whether that resource has already been created. The record that holds this is the **state**. The state links the resources written in the configuration to the things that were actually created.

![A triangle of the configuration files, the state, and the real resources. plan compares the configuration with the state, also checks the difference between the state and the real resources, and builds a plan. apply changes the real resources and updates the state](../images/state-triangle.svg)

`terraform plan` compares three things to build a plan: the configuration files (the desired shape), the state (the result of the last `apply`), and the real resources (the current shape). The state also records the attributes of resources, so with `-refresh=false` you can skip querying the real things and plan from only the difference between the configuration and the state.

## Where the state is

By default, the state is written as JSON to a file named `terraform.tfstate` in the working directory. This is called the **local state**. It is updated every time you run `terraform apply`.

```console
$ mkdir state-demo
$ cd state-demo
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
      version = "~> 2.9"
    }
  }
}

resource "random_pet" "name" {
  length = 2
}

resource "local_file" "greeting" {
  filename = "${path.module}/greeting.txt"
  content  = "Hello, ${random_pet.name.id}!\n"
}
```

```console
$ terraform apply -auto-approve -no-color | grep -E 'Creation complete|Apply complete'
random_pet.name: Creation complete after 0s [id=fond-calf]
local_file.greeting: Creation complete after 0s [id=ff3bb97d3db08ed0157e2443c3edae4fbb38aab4]
Apply complete! Resources: 2 added, 0 changed, 0 destroyed.
$ ls
greeting.txt  main.tf  terraform.tfstate
$ terraform state list
local_file.greeting
random_pet.name
```

You can display the contents of the state in a readable form with `terraform show`.

```console
$ terraform show -no-color
# local_file.greeting:
resource "local_file" "greeting" {
    content              = <<-EOT
        Hello, fond-calf!
    EOT
    content_base64sha256 = "DI37s+d3Ng6nse24kjkseB76Odopx7mo0dxvofdRxjc="
    content_base64sha512 = "0O60wabdif6YGjPVqijxBxdxumr59XLW1xtN6+geoRcvqq/2Vmztxd+ogVs7h/lGrYHRIu6QjoQg2EHZVJO4sA=="
    content_md5          = "09c3091d60e3c5aca7628e20572cad5d"
    content_sha1         = "ff3bb97d3db08ed0157e2443c3edae4fbb38aab4"
    content_sha256       = "0c8dfbb3e777360ea7b1edb892392c781efa39da29c7b9a8d1dc6fa1f751c637"
    content_sha512       = "d0eeb4c1a6dd89fe981a33d5aa28f1071771ba6af9f572d6d71b4debe81ea1172faaaff6566cedc5dfa8815b3b87f946ad81d122ee908e8420d841d95493b8b0"
    directory_permission = "0777"
    file_permission      = "0777"
    filename             = "./greeting.txt"
    id                   = "ff3bb97d3db08ed0157e2443c3edae4fbb38aab4"
}

# random_pet.name:
resource "random_pet" "name" {
    id        = "fond-calf"
    length    = 2
    separator = "-"
}
```

You can see that the `id` of `random_pet.name` went into the `content` of `local_file.greeting`. The state records the resource attributes as they are.

## If you lose the state

The state is Terraform's memory. If you lose it, Terraform forgets that the resources already exist. Let's delete the state file and run `plan`.

```console
$ rm terraform.tfstate terraform.tfstate.backup
rm: cannot remove 'terraform.tfstate.backup': No such file or directory
$ terraform plan -no-color | grep -E '^  # |^Plan:'
  # local_file.greeting will be created
  # random_pet.name will be created
Plan: 2 to add, 0 to change, 0 to destroy.
```

The file has actually been created, yet the plan says it will create both resources anew. If you `apply`, `random_pet` is created anew under a different name, and `local_file` overwrites the file at the same path. If the resources exist but you have lost the state, bring them back into the state with `terraform import` ([`import`: bring an existing resource under management](../refactor/import.md)).

## Rules for handling state

The state is an operational asset as important as the configuration. Follow these rules.

- Do not edit the state file by hand. For renaming and importing, use the `terraform state` commands and the `moved` and `import` blocks.
- A state file can contain sensitive information in plaintext. Keep it out of version control. Restrict access to it ([Handling sensitive information](../secrets/README.md)).
- When several people or CI handle the same configuration, put the state in a shared place that everyone can use, and use locking to prevent simultaneous runs ([`backend`: change where state is stored](backend.md), [Locking and `terraform force-unlock`](locking.md)).
