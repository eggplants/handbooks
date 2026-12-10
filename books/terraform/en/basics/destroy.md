# `terraform destroy`: remove what you created

`terraform destroy` deletes everything this configuration manages. Use it to clean up what you created in an experiment, or when a whole environment is no longer needed. `terraform destroy` is an alias for `terraform apply -destroy`, and the flow of showing the plan, getting approval, and applying is the same as for `apply`.

## Delete everything

Start from the point where the same configuration as on the previous pages has been applied.

```console
$ mkdir hello
$ cd hello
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
$ terraform destroy
random_pet.name: Refreshing state... [id=evident-gibbon]
local_file.greeting: Refreshing state... [id=4df785c26d5843117a115895e31894e9644a3294]

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  - destroy

Terraform will perform the following actions:

  # local_file.greeting will be destroyed
  - resource "local_file" "greeting" {
      - content              = <<-EOT
            Hello, evident-gibbon!
        EOT -> null
      - content_base64sha256 = "vYUK9hgE6n37mPvSCep4Nps7fmLGagSZXpbAbEvnNnQ=" -> null
      - content_base64sha512 = "+Fpjcxxfy5sgYIDROR22Ym7kllDNG+vxoxzQpF2zHagfRGiksx69v2kjgtPiWThYDeQ4GjpUbvAhoikBMGIqZQ==" -> null
      - content_md5          = "a5c3a167735d4bf3c574e7ecae568718" -> null
      - content_sha1         = "4df785c26d5843117a115895e31894e9644a3294" -> null
      - content_sha256       = "bd850af61804ea7dfb98fbd209ea78369b3b7e62c66a04995e96c06c4be73674" -> null
      - content_sha512       = "f85a63731c5fcb9b206080d1391db6626ee49650cd1bebf1a31cd0a45db31da81f4468a4b31ebdbf692382d3e25938580de4381a3a546ef021a2290130622a65" -> null
      - directory_permission = "0777" -> null
      - file_permission      = "0777" -> null
      - filename             = "./greeting.txt" -> null
      - id                   = "4df785c26d5843117a115895e31894e9644a3294" -> null
    }

  # random_pet.name will be destroyed
  - resource "random_pet" "name" {
      - id        = "evident-gibbon" -> null
      - length    = 2 -> null
      - separator = "-" -> null
    }

Plan: 0 to add, 0 to change, 2 to destroy.

Do you really want to destroy all resources?
  Terraform will destroy all your managed infrastructure, as shown above.
  There is no undo. Only 'yes' will be accepted to confirm.

  Enter a value: yes

local_file.greeting: Destroying... [id=4df785c26d5843117a115895e31894e9644a3294]
local_file.greeting: Destruction complete after 0s
random_pet.name: Destroying... [id=evident-gibbon]
random_pet.name: Destruction complete after 0s

Destroy complete! Resources: 2 destroyed.
```

The lines of the plan start with `-`, and every resource is deleted. The approval prompt is `Do you really want to destroy all resources?`, not the `Do you want to perform these actions?` of `apply`. Deletion cannot be undone, so the wording draws your attention to it.

The order of deletion is the reverse of creation. Because `local_file.greeting` uses `random_pet.name`, Terraform deletes `local_file.greeting`, the one that uses it, first, and then deletes `random_pet.name`.

```console
$ ls
main.tf  terraform.tfstate  terraform.tfstate.backup
$ terraform state list
$ cat terraform.tfstate
{
  "version": 4,
  "terraform_version": "1.17.3",
  "serial": 6,
  "lineage": "0857e2c4-dd07-dcc2-6c55-026b9471fbcd",
  "outputs": {},
  "resources": [],
  "check_results": null
}
```

`greeting.txt` is gone, and the state file now records no resources at all (`"resources": []`). The state file itself is not deleted and stays. If you no longer need the whole working directory, you can delete the directory after `terraform destroy`.

If you only want to see what would be deleted before you run it, use `terraform plan -destroy`. It shows the same plan that `terraform destroy` shows first, without asking for approval.

## Remove it from the configuration and apply

When you want to delete only some things, the basic method is to delete the block from the configuration and run `terraform apply`. Anything that is in the state file but not in the configuration becomes a target for deletion.

Delete the `local_file.greeting` block from the configuration.

```diff
-resource "local_file" "greeting" {
-  filename = "${path.module}/greeting.txt"
-  content  = "Hello, ${random_pet.name.id}!\n"
-}
```

```console
$ terraform apply
local_file.greeting: Refreshing state... [id=db3edfd0bb6e9dde5d8bcc58fd7cccf015c0eb20]
random_pet.name: Refreshing state... [id=exact-poodle]

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  - destroy

Terraform will perform the following actions:

  # local_file.greeting will be destroyed
  # (because local_file.greeting is not in configuration)
  - resource "local_file" "greeting" {
      - content              = <<-EOT
            Hello, exact-poodle!
        EOT -> null
      - content_base64sha256 = "I5ybUh3UeblaOo4GrC/43cdHNDdP/ndHHRZaxpZzXhI=" -> null
      - content_base64sha512 = "euJHqGFU1ICgOrhUldGUE7G1Vj4I28AEvFhxzIRw9hDfpTrhIKZx0eikeI6LB9L6dJtD1MyavWtiwMmC4h5abw==" -> null
      - content_md5          = "ed895f209a5086031333ccfcbf0ab745" -> null
      - content_sha1         = "db3edfd0bb6e9dde5d8bcc58fd7cccf015c0eb20" -> null
      - content_sha256       = "239c9b521dd479b95a3a8e06ac2ff8ddc74734374ffe77471d165ac696735e12" -> null
      - content_sha512       = "7ae247a86154d480a03ab85495d19413b1b5563e08dbc004bc5871cc8470f610dfa53ae120a671d1e8a4788e8b07d2fa749b43d4cc9abd6b62c0c982e21e5a6f" -> null
      - directory_permission = "0777" -> null
      - file_permission      = "0777" -> null
      - filename             = "./greeting.txt" -> null
      - id                   = "db3edfd0bb6e9dde5d8bcc58fd7cccf015c0eb20" -> null
    }

Plan: 0 to add, 0 to change, 1 to destroy.

Do you want to perform these actions?
  Terraform will perform the actions described above.
  Only 'yes' will be accepted to approve.

  Enter a value: yes

local_file.greeting: Destroying... [id=db3edfd0bb6e9dde5d8bcc58fd7cccf015c0eb20]
local_file.greeting: Destruction complete after 0s

Apply complete! Resources: 0 added, 0 changed, 1 destroyed.
```

`# (because local_file.greeting is not in configuration)` explains the reason for the deletion: the resource is not in the configuration. `random_pet.name` stays because it is in the configuration.

## Delete what you name

With `-target`, you can delete the named resource and leave the configuration as it is. Whatever depends on the named resource is deleted along with it. It is a means for when deleting from the configuration and running `apply` is not an option, but as the warning says, it is a feature for exceptional cases.

```console
$ terraform destroy -target=local_file.greeting
random_pet.name: Refreshing state... [id=exact-poodle]
local_file.greeting: Refreshing state... [id=db3edfd0bb6e9dde5d8bcc58fd7cccf015c0eb20]

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  - destroy

Terraform will perform the following actions:

  # local_file.greeting will be destroyed
  - resource "local_file" "greeting" {
      - content              = <<-EOT
            Hello, exact-poodle!
        EOT -> null
      - content_base64sha256 = "I5ybUh3UeblaOo4GrC/43cdHNDdP/ndHHRZaxpZzXhI=" -> null
      - content_base64sha512 = "euJHqGFU1ICgOrhUldGUE7G1Vj4I28AEvFhxzIRw9hDfpTrhIKZx0eikeI6LB9L6dJtD1MyavWtiwMmC4h5abw==" -> null
      - content_md5          = "ed895f209a5086031333ccfcbf0ab745" -> null
      - content_sha1         = "db3edfd0bb6e9dde5d8bcc58fd7cccf015c0eb20" -> null
      - content_sha256       = "239c9b521dd479b95a3a8e06ac2ff8ddc74734374ffe77471d165ac696735e12" -> null
      - content_sha512       = "7ae247a86154d480a03ab85495d19413b1b5563e08dbc004bc5871cc8470f610dfa53ae120a671d1e8a4788e8b07d2fa749b43d4cc9abd6b62c0c982e21e5a6f" -> null
      - directory_permission = "0777" -> null
      - file_permission      = "0777" -> null
      - filename             = "./greeting.txt" -> null
      - id                   = "db3edfd0bb6e9dde5d8bcc58fd7cccf015c0eb20" -> null
    }

Plan: 0 to add, 0 to change, 1 to destroy.
╷
│ Warning: Resource targeting is in effect
│
│ You are creating a plan with the -target option, which means that the result
│ of this plan may not represent all of the changes requested by the current
│ configuration.
│
│ The -target option is not for routine use, and is provided only for
│ exceptional situations such as recovering from errors or mistakes, or when
│ Terraform specifically suggests to use it as part of an error message.
╵

Do you really want to destroy all resources?
  Terraform will destroy all your managed infrastructure, as shown above.
  There is no undo. Only 'yes' will be accepted to confirm.

  Enter a value: yes

local_file.greeting: Destroying... [id=db3edfd0bb6e9dde5d8bcc58fd7cccf015c0eb20]
local_file.greeting: Destruction complete after 0s
╷
│ Warning: Applied changes may be incomplete
│
│ The plan was created with the -target option in effect, so some changes
│ requested in the configuration may have been ignored and the output values
│ may not be fully updated. Run the following command to verify that no other
│ changes are pending:
│     terraform plan
│
│ Note that the -target option is not suitable for routine use, and is provided
│ only for exceptional situations such as recovering from errors or mistakes,
│ or when Terraform specifically suggests to use it as part of an error
│ message.
╵

Destroy complete! Resources: 1 destroyed.
```

The warning says that this plan does not apply the whole configuration. Nothing depends on `local_file.greeting`, so it is the only thing deleted. `random_pet.name` remains, and `local_file.greeting`, which is still in the configuration, appears in the next `terraform plan` as something to create again. If you leave the state and the configuration out of step through `-target`, later work becomes harder to follow.

## Prevent deletion

Put `prevent_destroy = true` in the `lifecycle` block of anything that must not be deleted. A plan that would delete that resource stops with an error ([`lifecycle`: change how replacement and deletion behave](../resources/lifecycle.md)).

## Main options

`terraform destroy` accepts the options of `apply` except `-destroy`, `-refresh-only`, and `-replace`. It does not accept a plan file. With `-auto-approve` you can skip approval. Because deletion cannot be undone, though, check what will be deleted before you use it, even inside automation.
