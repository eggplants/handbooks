# `validation` / `sensitive` / `nullable`: set conditions on input

Besides a type, an input variable has arguments that decide what conditions its value must satisfy and how the value is handled.

## `validation`: validate the value

A `validation` block accepts only values for which `condition` becomes `true`. When it becomes `false`, Terraform stops on the spot with an error that carries the `error_message`. You can catch mistakes in input before any resource starts being created.

```console
$ mkdir validation
$ cd validation
```

```hcl
variable "port" {
  type = number

  validation {
    condition     = var.port >= 1024 && var.port <= 65535
    error_message = "The port must be between 1024 and 65535."
  }
}

output "port" {
  value = var.port
}
```

```console
$ terraform plan -var port=80

Planning failed. Terraform encountered an error while generating this plan.

╷
│ Error: Invalid value for variable
│
│   on main.tf line 1:
│    1: variable "port" {
│     ├────────────────
│     │ var.port is 80
│
│ The port must be between 1024 and 65535.
│
│ This was checked by the validation rule at main.tf:4,3-13.
╵
```

The error shows the location of the `validation` block that failed and the `error_message`. You can write several `validation` blocks. All of them are evaluated, and every one that fails is reported.

To check the shape of a string, combine `can()` and `regex()`. `can()` returns `true` if the expression in its argument does not produce an error. `regex()` produces an error when there is no match, so it can be used as a function that tells you whether there is a match.

```hcl
variable "env" {
  type = string

  validation {
    condition     = contains(["dev", "stg", "prod"], var.env)
    error_message = "env must be one of dev, stg, prod."
  }

  validation {
    condition     = can(regex("^[a-z]+$", var.env))
    error_message = "env must be lowercase letters only."
  }
}
```

```console
$ terraform plan -var env=Prod

Planning failed. Terraform encountered an error while generating this plan.

╷
│ Error: Invalid value for variable
│
│   on main.tf line 1:
│    1: variable "env" {
│     ├────────────────
│     │ var.env is "Prod"
│
│ env must be one of dev, stg, prod.
│
│ This was checked by the validation rule at main.tf:4,3-13.
╵
╷
│ Error: Invalid value for variable
│
│   on main.tf line 1:
│    1: variable "env" {
│     ├────────────────
│     │ var.env is "Prod"
│
│ env must be lowercase letters only.
│
│ This was checked by the validation rule at main.tf:9,3-13.
╵
```

Both `validation` blocks fail, so two errors appear.

In the `condition` expression, you can refer to other variables as well as the variable itself. This lets you validate the relationship between several variables.

```hcl
variable "min" {
  type = number
}

variable "max" {
  type = number

  validation {
    condition     = var.max >= var.min
    error_message = "max must be greater than or equal to min."
  }
}
```

```console
$ terraform plan -var min=10 -var max=5

Planning failed. Terraform encountered an error while generating this plan.

╷
│ Error: Invalid value for variable
│
│   on main.tf line 5:
│    5: variable "max" {
│     ├────────────────
│     │ var.max is 5
│     │ var.min is 10
│
│ max must be greater than or equal to min.
│
│ This was checked by the validation rule at main.tf:8,3-13.
╵
```

The condition of a `validation` must include the variable itself (`var.<name>`). Beyond that, it can also refer to other variables, local values, data sources, and resources. This was added in Terraform 1.9. Checking the result after something is created, or circumstances outside the configuration, is the job of `precondition`, `postcondition`, and `check` ([`precondition` / `postcondition` / `check`: verify assumptions and results](../resources/conditions.md)).

## `sensitive`: hide the value

The value of a variable with `sensitive = true` is displayed as `(sensitive value)` in the output of `plan` and `apply`. This keeps passwords and tokens from appearing on the screen or in logs.

```hcl
variable "password" {
  type      = string
  sensitive = true
}

output "echo" {
  value = var.password
}
```

```console
$ terraform plan -var password=hunter2
╷
│ Error: Output refers to sensitive values
│
│   on main.tf line 6:
│    6: output "echo" {
│
│ To reduce the risk of accidentally exporting sensitive data that was intended
│ to be only internal, Terraform requires that any root module output
│ containing sensitive data be explicitly marked as sensitive, to confirm your
│ intent.
│
│ If you do intend to export this data, annotate the output value as sensitive
│ by adding the following argument:
│     sensitive = true
╵
```

If an output value of the root module is built from a sensitive variable but is not marked `sensitive`, it is an error. An output value of a child module does not cause the error. This keeps you from displaying the value by accident.

If you add `sensitive = true` to the output value, the error goes away.

```hcl
variable "password" {
  type      = string
  sensitive = true
}

output "echo" {
  value     = var.password
  sensitive = true
}
```

```console
$ terraform apply -auto-approve -var password=hunter2

Changes to Outputs:
  + echo = (sensitive value)

You can apply this plan to save these new output values to the Terraform state,
without changing any real infrastructure.

Apply complete! Resources: 0 added, 0 changed, 0 destroyed.

Outputs:

echo = <sensitive>
$ terraform output
echo = <sensitive>
$ terraform output -raw echo
hunter2
```

Only `terraform output` with no arguments displays `<sensitive>`. If you give the name of an output value, or add `-raw` or `-json`, the value is printed. `sensitive` is a mark that keeps the value **off the screen and out of logs**. The value stays in the state file in plaintext.

```console
$ grep -A3 '"echo"' terraform.tfstate
    "echo": {
      "value": "hunter2",
      "type": "string",
      "sensitive": true
```

[Handling sensitive information](../secrets/README.md) covers how to handle state files.

## `nullable`: whether `null` is accepted

By default, a variable accepts `null`. If the caller passes `null`, the value becomes `null` even when there is a `default`. If you want the `default` to be used, set `nullable = false`. When `null` is passed, the `default` is used.

```hcl
variable "greeting" {
  type    = string
  default = "Hello"
}

variable "farewell" {
  type     = string
  default  = "Bye"
  nullable = false
}
```

Pass `null` to both. `null` cannot be written with `-var` (for a `string` variable it becomes the string `"null"`, and for a `number` variable it is a type error), so write it in a `.tfvars` file.

```hcl
greeting = null
farewell = null
```

```console
$ echo 'var.greeting' | terraform console -var-file=nulls.tfvars
tostring(null)
$ echo 'var.farewell' | terraform console -var-file=nulls.tfvars
"Bye"
```

`greeting` stays `null` (`console` displays a typed `null` as `tostring(null)`), and `farewell` became the `default`, `"Bye"`. When you write a module, add `nullable = false` to a variable that has a `default`. Then the default value is used even if the caller passes `null`.
