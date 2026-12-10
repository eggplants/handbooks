# `locals` / `output`: name an expression, return a result

## `locals`: local values

A `locals` block gives a name to an expression. You do not have to write the same expression many times, and the name can convey what the expression means. You refer to a local value as `local.<name>` (the block is `locals`, plural, and the reference is `local`, singular).

```console
$ mkdir locals
$ cd locals
```

```hcl
variable "project" {
  type    = string
  default = "demo"
}

variable "env" {
  type    = string
  default = "dev"
}

locals {
  prefix = "${var.project}-${var.env}"
  common_tags = {
    Project = var.project
    Env     = var.env
  }
  bucket_name = "${local.prefix}-assets"
}

output "bucket_name" {
  value = local.bucket_name
}

output "tags" {
  value = local.common_tags
}
```

```console
$ terraform apply -auto-approve | sed -n '/^Outputs:/,$p'
Outputs:

bucket_name = "demo-dev-assets"
tags = {
  "Env" = "dev"
  "Project" = "demo"
}
```

You can write as many `locals` blocks as you like in one configuration. A local value can refer to other local values (`bucket_name` uses `local.prefix`). The order of references is decided by dependencies, not by the order in which you wrote them. However, if references form a cycle, it is an error.

Unlike a variable, a local value cannot receive a value from outside the configuration. Use it for intermediate results of a calculation and for values used in several places. If you overuse it, the origin of a value becomes hard to follow. An expression used only once is easier to read when you write it directly where it is used.

## `output`: output values

An `output` block returns the result of the configuration to the outside. In the root module it is displayed at the end of `apply` and can be retrieved with `terraform output`. In a child module, the parent receives it as `module.<name>.<output name>`.

```hcl
variable "name" {
  type    = string
  default = "world"
}

output "greeting" {
  description = "The greeting message."
  value       = "Hello, ${var.name}!"
}

output "info" {
  value = {
    name   = var.name
    length = length(var.name)
  }
}
```

```console
$ terraform apply -auto-approve | sed -n '/^Outputs:/,$p'
Outputs:

greeting = "Hello, world!"
info = {
  "length" = 5
  "name" = "world"
}
```

These are the arguments of an `output` block.

| Argument | What it does |
|---|---|
| `value` | The value to return (required) |
| `description` | A description of the output value |
| `sensitive` | When `true`, hides the value on screen |
| `deprecated` | Marks it as deprecated; for an output of a child module, the caller gets a warning (it cannot be set on an output of the root module) |
| `type` | Specifies the type of the value |
| `precondition` | A condition to check before outputting ([`precondition` / `postcondition` / `check`: verify assumptions and results](../resources/conditions.md)) |
| `depends_on` | States explicitly what the output depends on |
| `ephemeral` | When `true`, the value is not recorded in the state file. Usable only for outputs of child modules ([Handling sensitive information](../secrets/README.md)) |

## Retrieve values with `terraform output`

`terraform output` displays the output values recorded in the state file. Without an argument it displays all the output values. If you give a name, it displays only that value.

```console
$ terraform output
greeting = "Hello, world!"
info = {
  "length" = 5
  "name" = "world"
}
$ terraform output greeting
"Hello, world!"
```

`-raw` prints a string value without quotation marks. `-json` prints JSON. Both are convenient in scripts.

```console
$ terraform output -raw greeting
Hello, world!
$ terraform output -json info
{"length":5,"name":"world"}
$ terraform output -json info | jq -r .length
5
```

`-raw` can be used only with values of simple types such as strings, numbers, and booleans. Using it on a list or an object is an error.

```console
$ terraform output -raw info
╷
│ Error: Unsupported value for raw output
│
│ The -raw option only supports strings, numbers, and boolean values, but
│ output value "info" is object.
│
│ Use the -json option for machine-readable representations of output values
│ that have complex types.
╵
```

Output values are updated only after `apply`. Even if you change a value and run `terraform plan`, the result of `terraform output` does not change until you run `apply`.
