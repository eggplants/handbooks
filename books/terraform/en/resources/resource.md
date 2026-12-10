# `resource`: declare what to manage

A `resource` block declares one thing for Terraform to manage. You write the type and the name in the form `resource "<type>" "<name>"`. The type starts with the name of the provider that offers the resource (`local` for `local_file`).

## Declare a resource

```console
$ mkdir demo
$ cd demo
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

`random_pet.name` is referred to by the `content` of `local_file.greeting`. When you refer to a resource's value, write `<type>.<name>.<attribute>`. We go on as if this configuration had been applied with `terraform init` and `terraform apply`.

## Arguments and attributes

What you write in the body of a block is called an argument, and the values a resource has are called attributes. An argument is a value that the person writing the configuration sets. Attributes include the arguments, plus values that the provider decides after the resource is created (such as `id`). What you can refer to are attributes, and arguments can be referred to as attributes too.

`terraform state show` displays all the attributes of one resource, as recorded in the state file.

```console
$ terraform state show random_pet.name
# random_pet.name:
resource "random_pet" "name" {
    id        = "heroic-gelding"
    length    = 2
    separator = "-"
}
$ terraform state show local_file.greeting
# local_file.greeting:
resource "local_file" "greeting" {
    content              = <<-EOT
        Hello, heroic-gelding!
    EOT
...
    directory_permission = "0777"
    file_permission      = "0777"
    filename             = "./greeting.txt"
    id                   = "3b5b842969f37db58acce6f3b359a6a4f50ea4ab"
}
```

`length` and `separator` of `random_pet.name` are arguments, and `id` is an attribute decided after creation. We did not write `separator`, but the provider filled in the default `"-"` and records it as an attribute. `content_sha1` (omitted from the output) and `id` of `local_file.greeting` are also attributes decided after creation.

When you use an attribute of another resource as an argument, `terraform` treats the side that refers as depending on the side that is referred to, and decides the order of creation accordingly ([References and dependencies](dependencies.md)).

## Resource addresses

The state file, and options such as `-target` and `-replace`, refer to a resource by its **address**. An address is the names used in the configuration, written one after another.

| Address | What it points to |
|---|---|
| `local_file.greeting` | A resource in the root module |
| `local_file.files[0]` | Instance 0, created with `count` |
| `local_file.files["a"]` | The instance with the key `"a"`, created with `for_each` |
| `module.app.local_file.greeting` | A resource inside the module `app` |
| `data.local_file.motd` | A data source |

When you pass an address that contains double quotes in a shell, enclose the whole thing in single quotes (`'local_file.files["a"]'`).

## Arguments that every resource accepts

Besides the arguments the provider defines, there are arguments that work the same way in every resource. They are called meta-arguments.

| Meta-argument | What it does | Chapter |
|---|---|---|
| `depends_on` | Adds an explicit dependency | [References and dependencies](dependencies.md) |
| `count` | Creates a given number of instances of the same configuration | [`count` / `for_each`: create several of the same thing](count-for-each.md) |
| `for_each` | Creates an instance for each element of a map or set | [`count` / `for_each`: create several of the same thing](count-for-each.md) |
| `provider` | Which provider configuration to use, when there are several | [`required_providers`: declare the providers you need](../providers/requirements.md) |
| `lifecycle` | Changes how replacement and deletion behave | [`lifecycle`: change how replacement and deletion behave](lifecycle.md) |

## `terraform_data`: a resource that only holds a value in state

`terraform_data` is a resource built into `terraform`, and it creates nothing. It returns the value you pass to `input` as `output` and records it in the state. Use it to trigger the replacement of other resources, or to decide a value once and keep it fixed.

| Attribute | Kind | What it does |
|---|---|---|
| `input` | Argument | The value to keep in the state. Any type will do |
| `output` | Attribute | The same value as `input`. It is recomputed when `input` changes |
| `triggers_replace` | Argument | When this value changes, the resource is replaced |
| `id` | Attribute | An identifier assigned to each resource |

Let's look at an example that uses `triggers_replace`.

```console
$ cd ..
$ mkdir tdata
$ cd tdata
```

```hcl
resource "terraform_data" "release" {
  triggers_replace = "2026-12"
  input            = "first release"
}

output "result" {
  value = terraform_data.release.output
}
```

```console
$ terraform apply -auto-approve

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  + create

Terraform will perform the following actions:

  # terraform_data.release will be created
  + resource "terraform_data" "release" {
      + id               = (known after apply)
      + input            = "first release"
      + output           = (known after apply)
      + triggers_replace = "2026-12"
    }

Plan: 1 to add, 0 to change, 0 to destroy.

Changes to Outputs:
  + result = (known after apply)
terraform_data.release: Creating...
terraform_data.release: Creation complete after 0s [id=3bf75aa6-e704-5286-845c-19ed26cb3a82]

Apply complete! Resources: 1 added, 0 changed, 0 destroyed.

Outputs:

result = "first release"
```

The `output` block displays a value after `apply`. Next, change `triggers_replace`.

```diff
 resource "terraform_data" "release" {
-  triggers_replace = "2026-12"
+  triggers_replace = "2027-01"
   input            = "first release"
 }
```

```console
$ terraform plan
terraform_data.release: Refreshing state... [id=3bf75aa6-e704-5286-845c-19ed26cb3a82]

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
-/+ destroy and then create replacement

Terraform will perform the following actions:

  # terraform_data.release must be replaced
-/+ resource "terraform_data" "release" {
      ~ id               = "3bf75aa6-e704-5286-845c-19ed26cb3a82" -> (known after apply)
      ~ output           = "first release" -> (known after apply)
      ~ triggers_replace = "2026-12" -> "2027-01"
        # (1 unchanged attribute hidden)
    }

Plan: 1 to add, 0 to change, 1 to destroy.

Changes to Outputs:
  ~ result = "first release" -> (known after apply)

───────────────────────────────────────────────────────────────────────────────

Note: You didn't use the -out option to save this plan, so Terraform can't
guarantee to take exactly these actions if you run "terraform apply" now.
```

A change to `input` is updated in place. A change to `triggers_replace` causes a replacement, as `must be replaced` and `-/+` show.

Older configurations sometimes do the same thing with `null_resource` from the `null` provider. `terraform_data` does not need a provider download and can also hold values through `input` and `output`, so use `terraform_data` when you write something new.
