# `terraform fmt` / `terraform validate`: format and check the configuration

Configuration files are read and written by people, so you want to check that they are formatted consistently and that what you wrote is correct before you run anything. `terraform fmt` tidies the formatting, and `terraform validate` checks the syntax and internal consistency. Neither looks at anything over the network or at the state of a cloud, and both finish using only local files, so you can run them casually when saving in an editor or in CI.

## `terraform fmt`: format the files

Prepare a configuration whose indentation and `=` alignment are uneven.

```console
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
length=2
  separator   =   "_"
}

resource "local_file" "greeting" {
    filename = "${path.module}/greeting.txt"
  content = "Hello, ${random_pet.name.id}!\n"
}
```

To see the differences without changing anything, add `-diff` and `-write=false`. `-diff` calls the external `diff` command, so `diff` must be in your `PATH`.

```console
$ terraform fmt -diff -write=false
main.tf
--- old/main.tf
+++ new/main.tf
@@ -12,11 +12,11 @@
 }

 resource "random_pet" "name" {
-length=2
-  separator   =   "_"
+  length    = 2
+  separator = "_"
 }

 resource "local_file" "greeting" {
-    filename = "${path.module}/greeting.txt"
-  content = "Hello, ${random_pet.name.id}!\n"
+  filename = "${path.module}/greeting.txt"
+  content  = "Hello, ${random_pet.name.id}!\n"
 }
```

Lines starting with `-` show the current way of writing, and lines starting with `+` show the formatted way. Indentation is set to two spaces, and the `=` signs of consecutive attributes line up vertically within a block. The space after `=` becomes one, and the space before it is only as much as it takes to line the `=` signs up. The core of the work is tidying whitespace, and it does not reorder attributes. It does, however, also rewrite some expressions, such as removing the `${}` from `"${var.x}"` to get `var.x` and turning `type = "string"` into `type = string`.

Run without options, it rewrites the files and prints the names of the files it rewrote.

```console
$ terraform fmt
main.tf
$ terraform fmt
```

If you run it again on files that are already formatted, nothing is printed, because no file was rewritten.

`terraform fmt` works on the `.tf`, `.tfvars`, `.tftest.hcl`, `.tfmock.hcl`, and `.tfquery.hcl` files in the working directory. To include subdirectories, add `-recursive`. It does not rewrite JSON-format files (such as `.tf.json`).

If you want CI to fail when any file is not formatted, add `-check`. It prints the names of the files that are not formatted and exits with exit code 3.

```console
$ terraform fmt -check; echo $?
main.tf
3
```

## `terraform validate`: check the configuration

`terraform validate` checks that the configuration is syntactically correct and that its references and types do not contradict one another. It uses information about providers, so run `terraform init` first. If you have not, it complains that a provider is missing, as follows.

```console
$ terraform validate
╷
│ Error: Missing required provider
│
│ This configuration requires provider registry.terraform.io/hashicorp/local,
│ but that provider isn't available. You may be able to install it
│ automatically by running:
│   terraform init
╵
╷
│ Error: Missing required provider
│
│ This configuration requires provider registry.terraform.io/hashicorp/random,
│ but that provider isn't available. You may be able to install it
│ automatically by running:
│   terraform init
╵
```

If you do not need state or a backend, you can add `-backend=false` to `init` and prepare only what `validate` needs.

```console
$ terraform init -backend=false
Initializing provider plugins...
- Finding hashicorp/random versions matching "~> 3.9"...
- Finding hashicorp/local versions matching "~> 2.9"...
- Installing hashicorp/local v2.9.1...
- Installed hashicorp/local v2.9.1 (signed by HashiCorp)
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (signed by HashiCorp)

Terraform has created a lock file .terraform.lock.hcl to record the provider
selections it made above. Include this file in your version control repository
so that Terraform can guarantee to make the same selections by default when
you run "terraform init" in the future.

Terraform has been successfully initialized!

You may now begin working with Terraform. Try running "terraform plan" to see
any changes that are required for your infrastructure. All Terraform commands
should now work.

If you ever set or change modules or backend configuration for Terraform,
rerun this command to reinitialize your working directory. If you forget, other
commands will detect it and remind you to do so if necessary.
$ terraform validate
Success! The configuration is valid.
```

`Success!` shows that nothing was wrong within what it checked.

If there is a mistake, it stops and shows where and why. Let's misspell a reference.

```console
$ terraform validate
╷
│ Error: Reference to undeclared resource
│
│   on main.tf line 21, in resource "local_file" "greeting":
│   21:   content  = "Hello, ${random_pet.nmae.id}!\n"
│
│ A managed resource "random_pet" "nmae" has not been declared in the root
│ module.
╵
```

The error says that line 21 of `main.tf` refers to a resource that has not been declared. When you misspell an attribute that does exist, it suggests a similar name.

```console
$ terraform validate
╷
│ Error: Unsupported attribute
│
│   on main.tf line 21, in resource "local_file" "greeting":
│   21:   content  = "Hello, ${random_pet.name.idd}!\n"
│
│ This object has no argument, nested block, or exported attribute named "idd".
│ Did you mean "id"?
╵
```

It also finds type mistakes and required arguments you forgot to write.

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
  length = "two"
}

resource "local_file" "greeting" {
  content = "Hello"
}
```

```console
$ terraform validate
╷
│ Error: Incorrect attribute value type
│
│   on main.tf line 15, in resource "random_pet" "name":
│   15:   length = "two"
│
│ Inappropriate value for attribute "length": a number is required.
╵
╷
│ Error: Missing required argument
│
│   on main.tf line 18, in resource "local_file" "greeting":
│   18: resource "local_file" "greeting" {
│
│ The argument "filename" is required, but no definition was found.
╵
```

When there are several errors, they are reported together. If there is a syntax error, however, the other checks do not run, and only the syntax error appears first. If you use it from an editor or CI, add `-json` to get output that a machine can read.

```console
$ terraform validate -json | jq -c '{valid, error_count, diagnostics: [.diagnostics[] | {severity, summary}]}'
{"valid":false,"error_count":2,"diagnostics":[{"severity":"error","summary":"Incorrect attribute value type"},{"severity":"error","summary":"Missing required argument"}]}
```

## What `validate` does not check

`validate` does not look at the outside world (the exception is when the backend is HCP Terraform and you have not passed a value for a required `const` variable; then it fetches the workspace variables). You can write a configuration whose syntax is correct but which fails when you run it. An example is a data source that reads a file that does not exist.

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.9"
    }
  }
}

data "local_file" "motd" {
  filename = "${path.module}/motd.txt"
}
```

```console
$ terraform validate
Success! The configuration is valid.
$ terraform plan
data.local_file.motd: Reading...

Planning failed. Terraform encountered an error while generating this plan.

╷
│ Error: Read local file data source error
│
│   with data.local_file.motd,
│   on main.tf line 10, in data "local_file" "motd":
│   10: data "local_file" "motd" {
│
│ The file at given path cannot be read.
│
│ +Original Error: open ./motd.txt: no such file or directory
╵
```

`validate` passes, and `plan` fails when it tries to read the file. Whether the file exists is a matter outside the configuration. For the configuration itself, `plan` includes the same checks as `validate` partway through. It does not check test files (`*.tftest.hcl`), so only `validate` finds mistakes in them.

Putting what you check before running in order gives the following.

1. `terraform fmt -check`: Is the formatting consistent?
2. `terraform validate`: Are the syntax and references correct?
3. `terraform plan`: Can it run, including the outside world?

`terraform validate` also accepts `-var` and `-var-file`. Unlike `plan`, it does not ask for values for ordinary variables. A value you pass is not used to check ordinary variables either, so the conditions of `validation` blocks are not evaluated. Only the variables whose values must be known before the configuration is loaded need you to pass a value ([`variable`: accept input](../values/variable.md)).
