# Variables and outputs

To make a configuration reusable, you need a way to take values in from outside the configuration, give them names and use them inside, and return the results to the outside. Terraform has three blocks that play these roles.

| Block | Role | How to refer to it |
|---|---|---|
| `variable` | Input variable. Takes a value from outside the configuration | `var.name` |
| `locals` | Local value. Gives an expression a name and reuses it inside the configuration | `local.name` |
| `output` | Output value. Takes the result of the configuration out | `terraform output`, or `module.x.name` in a parent module |

If you compare them to a function, input variables are the arguments, local values are the variables inside the function, and output values are the return values. In the root module (the configuration in the working directory), you pass input variables from the command line or from files, and output values are displayed at the end of `apply` and can be retrieved with `terraform output`. In a child module, the parent passes input variables in a `module` block and receives output values as `module.<name>.<output name>` ([Modules](../modules/README.md)).

Let's run a minimal configuration that uses all three together.

```console
$ mkdir values
$ cd values
```

```hcl
variable "name" {
  type    = string
  default = "World"
}

locals {
  greeting = "Hello, ${var.name}!"
}

output "greeting" {
  value = local.greeting
}
```

```console
$ terraform apply -auto-approve -var name=Terraform | grep -A2 '^Outputs'
Outputs:

greeting = "Hello, Terraform!"
$ terraform output
greeting = "Hello, Terraform!"
$ terraform output -raw greeting
Hello, Terraform!
```

The value passed with `-var` went into `local.greeting` and became the output value. `terraform output` displays the output values recorded in the state file. With `-raw`, it prints a string without quotation marks or a trailing newline, which makes it easy to assign to a shell variable.
