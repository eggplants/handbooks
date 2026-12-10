# Passing variable values and their precedence

You can pass values to the input variables of the root module in several ways. When you pass a value to the same variable in more than one way, the one with higher precedence is used.

![A diagram that lists the ways to pass variable values from lowest to highest precedence: default, the TF_VAR_ environment variable, terraform.tfvars, auto.tfvars, then -var-file and -var, with items further down taking precedence](../images/variable-precedence.svg)

| Rank | How to pass it | Notes |
|---|---|---|
| 1 (lowest) | `default` | The default value written in the declaration |
| 2 | The environment variable `TF_VAR_<name>` | Passed from the shell |
| 3 | `terraform.tfvars`, `terraform.tfvars.json` | Read automatically when placed in the working directory. If both define the same variable, the `.json` file wins |
| 4 | `*.auto.tfvars`, `*.auto.tfvars.json` | Same. Read in alphabetical order of file name |
| 5 (highest) | `-var-file=...`, `-var name=value` | Read in the order written on the command line. Later ones win |

A difference of a single rank changes the value that is finally used. We will add the methods one at a time and watch how the value changes.

## Check the precedence

```console
$ mkdir precedence
$ cd precedence
```

```hcl
variable "name" {
  type    = string
  default = "from-default"
}
```

If you pass an expression to `terraform console`, you can see the value of `var.name`. `console` also receives variable values the same way `plan` does. First, when nothing is passed.

```console
$ echo 'var.name' | terraform console
"from-default"
```

Pass it with the environment variable `TF_VAR_name`. The name is the variable name with `TF_VAR_` in front.

```console
$ echo 'var.name' | TF_VAR_name=from-env terraform console
"from-env"
```

If you create `terraform.tfvars`, it takes precedence over the environment variable.

```hcl
name = "from-tfvars"
```

```console
$ echo 'var.name' | TF_VAR_name=from-env terraform console
"from-tfvars"
```

`*.auto.tfvars` files are read after `terraform.tfvars`.

```hcl
name = "from-auto-tfvars"
```

```console
$ echo 'var.name' | terraform console
"from-auto-tfvars"
```

With `-var-file`, you have Terraform read a file whose name you give. You can use a file with a name that is not read automatically.

```hcl
name = "from-var-file"
```

```console
$ echo 'var.name' | terraform console -var-file=prod.tfvars
"from-var-file"
```

Finally, add `-var`.

```console
$ echo 'var.name' | terraform console -var-file=prod.tfvars -var name=from-cli
"from-cli"
```

`-var` and `-var-file` are read in the order written on the command line. When you pass the same variable several times, the last one written wins.

```console
$ echo 'var.name' | terraform console -var name=first -var name=second
"second"
```

## How to write a variable definition file

A `.tfvars` file is a simple HCL format that is just a list of `name = value` lines. You cannot write blocks such as `variable` or `resource`. Values can be written as HCL expressions, but function calls and references to other values are not allowed.

```hcl
name = "from-complex"
tags = ["a", "b"]
sizes = {
  small = 1
  large = 10
}
```

For types other than strings, write the value in a form that matches the `type` of the `variable`.

```hcl
variable "name" {
  type    = string
  default = "from-default"
}

variable "tags" {
  type    = list(string)
  default = []
}

variable "sizes" {
  type    = map(number)
  default = {}
}
```

```console
$ echo 'var.sizes.large' | terraform console -var-file=complex.tfvars
10
$ echo 'length(var.tags)' | terraform console -var-file=complex.tfvars
2
```

You can also write the same content in JSON. End the file name with `.tfvars.json`. `terraform.tfvars.json` and `*.auto.tfvars.json` are read automatically like their `.tfvars` counterparts. This is convenient for passing values that a tool generated.

```json
{
  "name": "from-json",
  "tags": ["x"]
}
```

```console
$ echo 'var.name' | terraform console -var-file=generated.tfvars.json
"from-json"
```

## Environment variables and complex types

The value of an environment variable becomes a string as it is when the variable's type is `string`. For types such as `list` and `map`, it is read as an HCL expression. Be careful with shell quoting when you write it.

```console
$ echo 'var.tags' | TF_VAR_tags='["env-a","env-b"]' terraform console
tolist([
  "env-a",
  "env-b",
])
```

`-var` works the same way: for complex types, write an HCL expression.

## Values for variables that are not declared

What happens when you pass a value for a name that is not declared with `variable` depends on how you pass it. `-var` makes it an error. A `.tfvars` file only gives a warning. An environment variable is ignored.

```console
$ echo 'var.name' | terraform console -var nope=1
╷
│ Error: Value for undeclared variable
│
│ A variable named "nope" was assigned on the command line, but the root module
│ does not declare a variable of that name. To use this value, add a "variable"
│ block to the configuration.
╵
```

```hcl
nope = 1
```

```console
$ echo 'var.name' | terraform console -var-file=extra.tfvars
╷
│ Warning: Value for undeclared variable
│
│ The root module does not declare a variable named "nope" but a value was
│ found in file "extra.tfvars". If you meant to use this value, add a
│ "variable" block to the configuration.
│
│ To silence these warnings, use TF_VAR_... environment variables to provide
│ certain "global" settings to all configurations in your organization. To
│ reduce the verbosity of these warnings, use the -compact-warnings option.
╵

"from-auto-tfvars"
```

A `.tfvars` file only gives a warning so that one file can be shared by several configurations.

## Which to use

- For values that change per environment, split them into files such as `prod.tfvars` and `dev.tfvars` and pick one with `-var-file`. You can put the files under version control and review them.
- For values specific to that working directory that you want read automatically, write them in `terraform.tfvars`.
- For values you do not want to leave in files, such as credentials, pass them with environment variables. Note, however, that the value of an environment variable is also part of the process environment and can be visible to other processes. [Handling sensitive information](../secrets/README.md) covers how to protect them.
- When you pass a value temporarily from CI, use `-var`. The command line appears in the process list, so it is not suited to secret values.
