# `variable`: accept input

A `variable` block declares a value that the configuration accepts from outside. The declared name can be referred to inside the configuration as `var.<name>`.

## Declare a variable

```console
$ mkdir var
$ cd var
```

```hcl
variable "name" {
  type        = string
  description = "Who to greet"
}

output "greeting" {
  value = "Hello, ${var.name}!"
}
```

`name` has no `default`, so if you run without passing a value, `terraform` asks for one. When it asks, it displays the text of `description`.

```console
$ terraform plan
var.name
  Who to greet

  Enter a value: World


Changes to Outputs:
  + greeting = "Hello, World!"

You can apply this plan to save these new output values to the Terraform state,
without changing any real infrastructure.

───────────────────────────────────────────────────────────────────────────────

Note: You didn't use the -out option to save this plan, so Terraform can't
guarantee to take exactly these actions if you run "terraform apply" now.
```

A person has to answer the question. In an environment that cannot ask questions (such as CI), add `-input=false` to stop it from asking. If there is no value, it stops with an error.

```console
$ terraform plan -input=false
╷
│ Error: No value for required variable
│
│   on main.tf line 1:
│    1: variable "name" {
│
│ The root module input variable "name" is not set, and has no default value.
│ Use a -var or -var-file command line argument to provide a value for this
│ variable.
╵
```

You can also pass a value with `-var` on the command line. The list of ways to pass values, `-var` included, and their precedence are covered in [Passing variable values and their precedence](passing.md).

```console
$ terraform plan -var name=Terra | grep greeting
  + greeting = "Hello, Terra!"
```

## Arguments

These are the arguments you can write in a `variable` block.

| Argument | What it does |
|---|---|
| `type` | The type of the value it accepts. The value is converted to this type |
| `default` | The value used when no value is passed. If you write it, the variable can be omitted |
| `description` | A description of the variable. Used in the prompt and in documentation |
| `validation` | A condition the value must satisfy ([`validation` / `sensitive` / `nullable`: set conditions on input](validation.md)) |
| `sensitive` | When `true`, hides the value in plans and output |
| `nullable` | When `false`, a passed `null` is replaced by the `default` (it is an error if there is no `default`) |
| `ephemeral` | When `true`, the value is not recorded in the state file or plans ([Handling sensitive information](../secrets/README.md)) |
| `deprecated` | Marks the variable as deprecated and shows a warning when a value is passed |
| `const` | When `true`, the variable can be used at the stage where the configuration is loaded |

If you omit `type`, a value of any type is accepted. Write `type` so that mistakes in input are caught early. How to write types is covered in [Type constraints and version constraints](../expr/constraints.md).

A value passed with `-var` is treated as a literal exactly as written when `type` is `string`, `number`, or `bool`, or when `type` is omitted (a variable without `type` receives a string). For complex types such as `list`, `map`, and `object`, and for `any`, it is read as an HCL expression.

```console
$ terraform plan -var 'name=["a"]' | grep greeting
  + greeting = "Hello, [\"a\"]!"
```

`name` is a `string`, so `["a"]` is a string of 5 characters, including the brackets and quotes.

## `deprecated`: phase out a variable

For a variable you plan to stop using, write in `deprecated` a sentence that points to what to move to. When a value is passed, that sentence is shown as a warning.

```hcl
variable "name" {
  type        = string
  description = "Who to greet"
}

variable "old" {
  type       = string
  default    = "x"
  deprecated = "Use name instead."
}

output "greeting" {
  value = "Hello, ${var.name}!"
}
```

```console
$ terraform plan -var name=Terra -var old=y | grep -B2 -A12 Warning
state, without changing any real infrastructure.
╷
│ Warning: Deprecated variable got a value
│
│   on main.tf line 9, in variable "old":
│    6: variable "old" {
│    7:   type       = string
│    8:   default    = "x"
│    9:   deprecated = "Use name instead."
│
│ Use name instead.
╵

─────────────────────────────────────────────────────────────────────────────
```

The warning conveys the `deprecated` text as it is. If you do not pass a value, no warning appears. If you set it on an input variable of a module, the warning appears for the caller of the module.

## `const`: a variable whose value is needed before loading

There are places where the value must be known at the stage where the configuration is loaded, such as `source` in a `module` block. To use a variable there, add `const = true` to the variable. A `const` variable must have its value decided at the time of `terraform init`, so you pass the value to `init` with `-var` as well. [`source`: where a module comes from](../modules/source.md) shows how to use it.

## Rules for variable names

Variable names follow the same identifier rules as resources. However, you cannot use names that have a special meaning in a `module` block, such as `source` and `count` ([Writing blocks and arguments](../config/syntax.md)).
