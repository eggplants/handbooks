# `terraform plan`: preview the changes

`terraform plan` compares the configuration files, the state file, and the real things, and shows what would happen if you ran `apply` as a plan. It only displays the plan and changes nothing. For that reason it is safe to run any number of times, and it is the thing you always read before `apply`.

## The first plan

In the `hello` directory, put one `terraform_data` in addition to `random_pet` and `local_file`. `terraform_data` is a built-in resource that creates nothing and only holds the value you give it in the state. We use it later to show a change that can be updated in place.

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

resource "terraform_data" "note" {
  input = "v1"
}
```

Initialize with `terraform init`, then look at the plan.

```console
$ terraform plan

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  + create

Terraform will perform the following actions:

  # local_file.greeting will be created
  + resource "local_file" "greeting" {
      + content              = (known after apply)
      + content_base64sha256 = (known after apply)
      + content_base64sha512 = (known after apply)
      + content_md5          = (known after apply)
      + content_sha1         = (known after apply)
      + content_sha256       = (known after apply)
      + content_sha512       = (known after apply)
      + directory_permission = "0777"
      + file_permission      = "0777"
      + filename             = "./greeting.txt"
      + id                   = (known after apply)
    }

  # random_pet.name will be created
  + resource "random_pet" "name" {
      + id        = (known after apply)
      + length    = 2
      + separator = "-"
    }

  # terraform_data.note will be created
  + resource "terraform_data" "note" {
      + id     = (known after apply)
      + input  = "v1"
      + output = (known after apply)
    }

Plan: 3 to add, 0 to change, 0 to destroy.

───────────────────────────────────────────────────────────────────────────────

Note: You didn't use the -out option to save this plan, so Terraform can't
guarantee to take exactly these actions if you run "terraform apply" now.
```

Read the plan in this order.

- `+ create` at the top is a list of the symbols for the actions that appear in this plan.
- `# local_file.greeting will be created` gives the address of the resource and what happens to it, in one line. In a plan, picking out and reading only these lines gives you the whole picture.
- Below `+ resource "local_file" "greeting" {` is the list of attributes the resource has. A `+` at the start of a line marks an attribute that is newly set.
- `(known after apply)` is a value that is not decided until the resource is actually created. `content`, which refers to the name from `random_pet`, also stays undecided until the name is decided.
- `Plan: 3 to add, 0 to change, 0 to destroy.` at the end gives the number of create, update, and destroy operations.

`Note: You didn't use the -out option` at the end of the plan says that this plan has not been saved, so if you run `terraform apply` later, Terraform builds the plan again from the state at that time. [`-out`: save a plan and apply it](../run/plan-file.md) covers how to save a plan and apply exactly what it says.

## Kinds of change

Apply once, then change the configuration and see how the plan changes. The command that applies is covered on the next page, so here we only use the result.

Change the value of `terraform_data` and the sentence written to the file.

```diff
 resource "local_file" "greeting" {
   filename = "${path.module}/greeting.txt"
-  content  = "Hello, ${random_pet.name.id}!\n"
+  content  = "Hi, ${random_pet.name.id}!\n"
 }

 resource "terraform_data" "note" {
-  input = "v1"
+  input = "v2"
 }
```

```console
$ terraform plan
terraform_data.note: Refreshing state... [id=f7638959-0138-5916-d1dd-5b55eec0f89b]
random_pet.name: Refreshing state... [id=credible-chipmunk]
local_file.greeting: Refreshing state... [id=8caf59a2abb48003ab966d2fe506e45173cb31ec]

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  ~ update in-place
-/+ destroy and then create replacement

Terraform will perform the following actions:

  # local_file.greeting must be replaced
-/+ resource "local_file" "greeting" {
      ~ content              = <<-EOT # forces replacement
          - Hello, credible-chipmunk!
          + Hi, credible-chipmunk!
        EOT
      ~ content_base64sha256 = "fnsw96EvxMIAWnOjWr5sciKzb/TBAWbT5xPOhIOo/m0=" -> (known after apply)
      ~ content_base64sha512 = "aW06vTFDCPou6eucTCOyytTbzD5vwhdlC55RfFnEHn8lLm215fH6r/W07CiahXbMouQMylK0UuLhuJOMhyKV/Q==" -> (known after apply)
      ~ content_md5          = "289a96e5011390a7644acf2cfff8a48d" -> (known after apply)
      ~ content_sha1         = "8caf59a2abb48003ab966d2fe506e45173cb31ec" -> (known after apply)
      ~ content_sha256       = "7e7b30f7a12fc4c2005a73a35abe6c7222b36ff4c10166d3e713ce8483a8fe6d" -> (known after apply)
      ~ content_sha512       = "696d3abd314308fa2ee9eb9c4c23b2cad4dbcc3e6fc217650b9e517c59c41e7f252e6db5e5f1faaff5b4ec289a8576cca2e40cca52b452e2e1b8938c872295fd" -> (known after apply)
      ~ id                   = "8caf59a2abb48003ab966d2fe506e45173cb31ec" -> (known after apply)
        # (3 unchanged attributes hidden)
    }

  # terraform_data.note will be updated in-place
  ~ resource "terraform_data" "note" {
        id     = "f7638959-0138-5916-d1dd-5b55eec0f89b"
      ~ input  = "v1" -> "v2"
      ~ output = "v1" -> (known after apply)
    }

Plan: 1 to add, 1 to change, 1 to destroy.

───────────────────────────────────────────────────────────────────────────────

Note: You didn't use the -out option to save this plan, so Terraform can't
guarantee to take exactly these actions if you run "terraform apply" now.
```

Two kinds of operation appear in the plan.

- `~` (update in-place): Updates an existing resource in place. The `input` of `terraform_data.note` changes as `"v1" -> "v2"`. The left of `->` is the current value, and the right is the value after the change.
- `-/+` (replace): Deletes an existing resource and creates it again. Because we changed `content` of `local_file.greeting`, the plan is to replace the file. The attribute marked `# forces replacement` is the cause of the replacement. For each attribute, the provider decides whether changing it can be done in place or needs a replacement. In the final `Plan: 1 to add, 1 to change, 1 to destroy.`, the replacement is counted both as a create operation and as a destroy operation.

A replacement has a bigger impact than an update. When `-/+` or `-` appears in a plan, always check what will be deleted and what will be replaced before you run it.

The main symbols that appear in a plan are as follows.

| Symbol | Meaning |
|---|---|
| `+` | Create |
| `-` | Destroy |
| `~` | Update in place |
| `-/+` | Destroy, then create a replacement |
| `+/-` | Create first, then destroy the old one (`create_before_destroy`) |
| `<=` | Read a data source |

## Learn about differences from the exit code

With `-detailed-exitcode`, whether there are changes shows up in the exit code. Use it in CI to decide whether "the plan has differences". When you want to look into what the differences are and stop on them, use `-json` and `jq` ([Inspect a plan with `jq` and stop CI](../recipes/plan-guard.md)).

| Exit code | Meaning |
|---|---|
| 0 | Succeeded, no differences |
| 1 | Error |
| 2 | Succeeded, there are differences |

```console
$ terraform plan -detailed-exitcode > /dev/null; echo $?
2
```

After you apply the differences and run it again, the exit code is 0.

```console
$ terraform plan -detailed-exitcode; echo $?
terraform_data.note: Refreshing state... [id=f7638959-0138-5916-d1dd-5b55eec0f89b]
random_pet.name: Refreshing state... [id=credible-chipmunk]
local_file.greeting: Refreshing state... [id=cf848e481a74646a4c127e21eefe0fe03493fa81]

No changes. Your infrastructure matches the configuration.

Terraform has compared your real infrastructure against your configuration and
found no differences, so no changes are needed.
0
```

If you specify a variable file that does not exist, it ends with an error and exit code 1.

```console
$ terraform plan -detailed-exitcode -var-file=missing.tfvars > /dev/null 2>&1; echo $?
1
```

## See what changed outside

The state file is a record as of the previous `apply`. Meanwhile, someone may change or delete the real thing without going through `terraform`. Before it builds a plan, `plan` checks the real thing and brings the record in line with it (refresh). This update happens only in memory, and the state file is not rewritten. Let's delete the file we created from outside `terraform`.

```console
$ rm greeting.txt
$ terraform plan
terraform_data.note: Refreshing state... [id=f7638959-0138-5916-d1dd-5b55eec0f89b]
random_pet.name: Refreshing state... [id=credible-chipmunk]
local_file.greeting: Refreshing state... [id=cf848e481a74646a4c127e21eefe0fe03493fa81]

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  + create

Terraform will perform the following actions:

  # local_file.greeting will be created
  + resource "local_file" "greeting" {
      + content              = <<-EOT
            Hi, credible-chipmunk!
        EOT
      + content_base64sha256 = (known after apply)
      + content_base64sha512 = (known after apply)
      + content_md5          = (known after apply)
      + content_sha1         = (known after apply)
      + content_sha256       = (known after apply)
      + content_sha512       = (known after apply)
      + directory_permission = "0777"
      + file_permission      = "0777"
      + filename             = "./greeting.txt"
      + id                   = (known after apply)
    }

Plan: 1 to add, 0 to change, 0 to destroy.

───────────────────────────────────────────────────────────────────────────────

Note: You didn't use the -out option to save this plan, so Terraform can't
guarantee to take exactly these actions if you run "terraform apply" now.
```

The plan says it will create `local_file.greeting` again (`+ create`). It does not, however, explain that "the file was deleted from outside". Of the changes that happened outside, an ordinary plan lists under "Objects have changed outside of Terraform" only the changes to attributes that are referenced by the resources or outputs the plan changes. In this example, no expression refers to an attribute of `local_file.greeting`. If another resource referred to `local_file.greeting.content_md5` and the plan updated it because of that change, the change in that attribute would be reported.

To check everything that changed outside, add `-refresh-only`.

```console
$ terraform plan -refresh-only
terraform_data.note: Refreshing state... [id=f7638959-0138-5916-d1dd-5b55eec0f89b]
random_pet.name: Refreshing state... [id=credible-chipmunk]
local_file.greeting: Refreshing state... [id=cf848e481a74646a4c127e21eefe0fe03493fa81]

Note: Objects have changed outside of Terraform

Terraform detected the following changes made outside of Terraform since the
last "terraform apply" which may have affected this plan:

  # local_file.greeting has been deleted
  - resource "local_file" "greeting" {
      - content              = <<-EOT
            Hi, credible-chipmunk!
        EOT -> null
      - content_base64sha256 = "TBSvVHIWVho/OnC1OHYi0t1br+t5Y0z/f4WP/Pkj17o=" -> null
      - content_base64sha512 = "5+Q4eZOSOm1SeqrLex5p4DgoAA0ukpRyr7uywsMP9KtzOWiIkPr7O80wigz1jvPcgSZOhV8CmAQUxO8x+8qspw==" -> null
      - content_md5          = "e5ca23e7cdf58c8c12b2f45f87766a90" -> null
      - content_sha1         = "cf848e481a74646a4c127e21eefe0fe03493fa81" -> null
      - content_sha256       = "4c14af547216561a3f3a70b5387622d2dd5bafeb79634cff7f858ffcf923d7ba" -> null
      - content_sha512       = "e7e4387993923a6d527aaacb7b1e69e03828000d2e929472afbbb2c2c30ff4ab7339688890fafb3bcd308a0cf58ef3dc81264e855f02980414c4ef31fbcaaca7" -> null
      - directory_permission = "0777" -> null
      - file_permission      = "0777" -> null
      - filename             = "./greeting.txt" -> null
      - id                   = "cf848e481a74646a4c127e21eefe0fe03493fa81" -> null
    }


This is a refresh-only plan, so Terraform will not take any actions to undo
these. If you were expecting these changes then you can apply this plan to
record the updated values in the Terraform state without changing any remote
objects.

───────────────────────────────────────────────────────────────────────────────

Note: You didn't use the -out option to save this plan, so Terraform can't
guarantee to take exactly these actions if you run "terraform apply" now.
```

`# local_file.greeting has been deleted` shows that the real thing is gone. "This is a refresh-only plan" shows that this plan only brings the record in the state file in line with the real thing, and that it does not include any operation that puts the real thing back. To bring the record in line, run `terraform apply -refresh-only`.

## Main options

Most of the options in this table also work with `terraform apply` and `terraform destroy`. `-out`, `-detailed-exitcode`, and `-generate-config-out` are `plan`-only options, and `destroy` also rejects `-destroy`, `-refresh-only`, and `-replace`.

| Option | What it does |
|---|---|
| `-out=PATH` | Saves the plan to a file |
| `-var 'NAME=VALUE'`, `-var-file=FILE` | Passes values to input variables ([Passing variable values and their precedence](../values/passing.md)) |
| `-destroy` | Makes the plan delete everything that is managed |
| `-refresh-only` | Makes the plan only update the state record to match the real thing |
| `-refresh=false` | Skips the refresh before planning. It is faster, but the plan may be based on an outdated record |
| `-minimal-refresh` | Skips the refresh of anything that did not change in the first plan |
| `-replace=ADDRESS` | Makes the plan replace the given resource ([`-replace`: replace a resource](../refactor/replace.md)) |
| `-target=ADDRESS` | Limits the operation to the given resource and what it depends on (with `destroy`, the given resource and what depends on it). It is a feature for exceptional situations |
| `-detailed-exitcode` | Reports whether there are differences through the exit code |
| `-lock=false`, `-lock-timeout=DURATION` | Does not take the state lock, or keeps trying to take it for up to the given time ([Locking and `terraform force-unlock`](../state/locking.md)) |
| `-parallelism=N` | The number of operations to run at the same time. The default is 10 |
| `-input=false` | Does not ask for input such as variable values. The approval question of `apply` and `destroy` remains |
| `-compact-warnings` | Shows only a summary of warnings when there are no errors |
| `-no-color` | Does not add color |
| `-generate-config-out=PATH` | Generates configuration for the resources of `import` blocks (experimental) |
