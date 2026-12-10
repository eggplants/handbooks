# Writing blocks and arguments

HCL has only two kinds of statement: arguments and blocks. An argument binds a name to the value of an expression. A block is a container that holds arguments and other blocks.

![A resource block as an example, with numbered annotations showing the block type, the labels, the arguments, a nested block, and the body](../images/block.svg)

## Arguments

An argument is written as `name = expression`. The expression on the right-hand side can be written in these ways, depending on the form of the value.

```hcl
name    = "greeting"                  # string
length  = 2                           # number
enabled = true                        # bool
tags    = ["a", "b"]                  # list
labels  = { env = "dev", team = "x" } # map (object)
parent  = null                        # no value
```

If you pass an expression to `terraform console`, you can check its value. Usage is covered in [Expressions and functions](../expr/README.md). Here we pass expressions one at a time and look at the values that come back.

```console
$ mkdir syntax
$ cd syntax
$ echo '"greeting"' | terraform console
"greeting"
$ echo '2' | terraform console
2
$ echo 'true' | terraform console
true
$ echo '["a", "b"]' | terraform console
[
  "a",
  "b",
]
$ echo '{ env = "dev", team = "x" }' | terraform console
{
  "env" = "dev"
  "team" = "x"
}
$ echo 'null' | terraform console
null
```

Lists and maps (objects) come back over several lines. You can check the type of a value with `type()`. `type()` is a function that works only in `terraform console`, and you cannot write it in a configuration.

```console
$ echo 'type(["a", "b"])' | terraform console
tuple([
    string,
    string,
])
$ echo 'type({ env = "dev", team = "x" })' | terraform console
object({
    env: string,
    team: string,
})
$ echo 'type([1, "a"])' | terraform console
tuple([
    number,
    string,
])
```

The type of `["a", "b"]` is displayed as `tuple`, not `list`. Values written with `[...]` and `{...}` are evaluated as a `tuple` and an `object`, just as written. If an argument asks for `list(string)` or `map(string)`, Terraform converts the value automatically and passes it. [Type constraints and version constraints](../expr/constraints.md) covers the kinds of types and the conversion rules.

## Blocks

A block consists of a type, labels, and a body enclosed in braces.

```hcl
resource "local_file" "greeting" {
  filename = "greeting.txt"
  content  = "hello\n"
}
```

`resource` is the type, and `"local_file"` and `"greeting"` are the labels. The number of labels is fixed for each type of block.

| Block type | Number of labels | What the labels mean |
|---|---|---|
| `resource`, `data` | 2 | The type of the resource, the name within the configuration |
| `variable`, `output`, `module`, `provider` | 1 | A name |
| `terraform`, `locals` | 0 | None |

Something written as a type and a name side by side, like `resource "local_file" "greeting"`, becomes the name that refers to that resource within the configuration. If you write `local_file.greeting`, other blocks can refer to this resource.

A block can contain other blocks. The `lifecycle` block is an example.

```hcl
resource "terraform_data" "a" {
  input = "x"

  lifecycle {
    prevent_destroy = true
  }
}
```

Arguments and nested blocks are written differently, and mixing them up causes an error. `lifecycle` is a nested block, written without `=`. If you write it with `=`, you have written an argument named `lifecycle`.

```hcl
resource "terraform_data" "a" {
  input = "x"

  lifecycle = {
    prevent_destroy = true
  }
}
```

```console
$ terraform validate
╷
│ Error: Unsupported argument
│
│   on main.tf line 4, in resource "terraform_data" "a":
│    4:   lifecycle = {
│
│ An argument named "lifecycle" is not expected here.
╵
```

Whether something is an argument or a block is decided by the type of the resource or block. The argument reference (Argument Reference) in a provider's documentation says whether it takes nested blocks. With `terraform providers schema -json`, you can look up, from the command line, the definitions of the providers you have locally ([Resources and data sources](../resources/README.md)).

## Comments

You can write comments in a configuration.

```hcl
# A comment runs to the end of the line
// This is also a comment to the end of the line
/* A comment that
   spans several lines */
```

`#` is the conventional way of writing, and `terraform fmt` does not change how comments are written.

## Naming

Names given to resources and variables (identifiers) can use letters (including non-ASCII letters), digits, underscores (`_`), and hyphens (`-`), and cannot start with a digit or a hyphen. Uppercase and lowercase are distinguished. By convention, use lowercase separated by underscores.

`source`, `version`, `count`, `for_each`, `depends_on`, `providers`, `ignore_nested_deprecations`, `lifecycle`, `locals`, `provider`, and `_` have special meanings inside `module` blocks. If you give an input variable of a module one of these names, the caller can no longer pass a value, so you cannot use them as variable names.

```hcl
variable "count" {}
```

```console
$ terraform validate
╷
│ Error: Invalid variable name
│
│   on main.tf line 1, in variable "count":
│    1: variable "count" {}
│
│ The variable name "count" is reserved due to its special meaning inside
│ module blocks.
╵
```

## References to named values

In an expression, you can refer to values declared in other blocks by name.

| What you write | What it refers to |
|---|---|
| `random_pet.name.id` | The attribute `id` of the resource `random_pet.name` |
| `data.local_file.motd.content` | An attribute of a data source |
| `var.name` | An input variable |
| `local.name` | A local value |
| `module.network.id` | An output value of the module `network` |
| `each.key`, `each.value` | The element `for_each` is currently processing |
| `count.index` | The index `count` is currently processing |
| `self` | The resource itself, inside provisioners, `postcondition`, and the `condition` of `action_trigger` (except `before_create`) |
| `path.module`, `path.root`, `path.cwd` | The paths of the module, the root module, and the working directory |
| `terraform.workspace` | The name of the selected workspace |

References starting with `path` and `terraform` can be checked in `terraform console`.

```console
$ echo 'path.module' | terraform console
"."
$ echo 'path.cwd' | terraform console
"/home/alice/work/syntax"
$ echo 'terraform.workspace' | terraform console
"default"
```

`path.module` is the directory that holds the file in which you wrote the expression, and it is `.` in the root module. `path.root` is the directory of the root module. `path.cwd` is the directory where you ran `terraform`, and its value changes with where you run it. To point to a file in the same place as the configuration, use `path.module`.

## Writing in JSON

In a `.tf.json` file you can write the same configuration in JSON. HCL and JSON differ only in how they are written, and they mean the same. Use JSON when you generate configuration with a program.

```hcl
resource "terraform_data" "json" {
  input = "from JSON"
}
```

This HCL means the same as the following JSON.

```json
{
  "resource": {
    "terraform_data": {
      "json": {
        "input": "from JSON"
      }
    }
  }
}
```

```console
$ terraform plan

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  + create

Terraform will perform the following actions:

  # terraform_data.a will be created
  + resource "terraform_data" "a" {
      + id     = (known after apply)
      + input  = "x"
      + output = (known after apply)
    }

  # terraform_data.json will be created
  + resource "terraform_data" "json" {
      + id     = (known after apply)
      + input  = "from JSON"
      + output = (known after apply)
    }

Plan: 2 to add, 0 to change, 0 to destroy.

───────────────────────────────────────────────────────────────────────────────

Note: You didn't use the -out option to save this plan, so Terraform can't
guarantee to take exactly these actions if you run "terraform apply" now.
```

The resource in `.tf.json` appears in the plan together with the resources in `.tf`. Still, write configuration that people read and write in HCL. JSON has no comment syntax like HCL's (a property named `"//"` is ignored as a comment), and `terraform fmt` does not format it.
