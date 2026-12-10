# Type constraints and version constraints

A constraint decides in advance the range that a configuration accepts. Type constraints decide the shape of the values a variable receives, and version constraints decide the versions of Terraform itself and of providers.

## Type constraints

In the `type` of a `variable`, you write the type of the value it receives. Types can be written in these forms.

| How you write it | Meaning |
|---|---|
| `string`, `number`, `bool` | String, number, boolean |
| `list(T)` | A sequence of elements of type `T` |
| `set(T)` | A collection of elements of type `T`, with no duplicates |
| `map(T)` | A map whose values have type `T` and whose keys are strings |
| `object({ NAME = T, ... })` | An object with a type decided for each attribute |
| `tuple([T1, T2, ...])` | A sequence with a type decided for each element |
| `any` | Any type will do |

If you omit `type`, a value of any type is accepted. It looks the same as `any`, but a value passed with `-var` is read as a string when `type` is omitted, and as an HCL expression with `any`. Write `type` so that mistakes in input are caught early.

You can wrap an object attribute in `optional()` to make it omittable. The second argument can hold the default used when it is omitted.

```console
$ mkdir types
$ cd types
```

```hcl
variable "server" {
  type = object({
    name = string
    port = optional(number, 8080)
    tags = optional(map(string), {})
  })
}
```

```hcl
server = {
  name = "web"
}
```

```console
$ echo 'var.server' | terraform console -var-file=server.tfvars
{
  "name" = "web"
  "port" = 8080
  "tags" = tomap({})
}
```

We did not write `port` or `tags`, so the defaults were filled in.

If the shape of a value does not match the type, it is an error. Let's look at a missing required attribute and at a value of the wrong type.

```hcl
server = {
  port = 80
}
```

```hcl
server = {
  name = "web"
  port = "http"
}
```

```console
$ terraform plan -var-file=missing.tfvars

Planning failed. Terraform encountered an error while generating this plan.

╷
│ Error: Invalid value for input variable
│
│   on missing.tfvars line 1:
│    1: server = {
│    2:   port = 80
│    3: }
│
│ The given value is not suitable for var.server declared at main.tf:1,1-18:
│ attribute "name" is required.
╵
$ terraform plan -var-file=wrongtype.tfvars

Planning failed. Terraform encountered an error while generating this plan.

╷
│ Error: Invalid value for input variable
│
│   on wrongtype.tfvars line 1:
│    1: server = {
│    2:   name = "web"
│    3:   port = "http"
│    4: }
│
│ The given value is not suitable for var.server declared at main.tf:1,1-18: a
│ number is required.
╵
```

## Automatic type conversion

Even when the types differ slightly, a value that can be converted safely is converted automatically. If you pass a list of numbers to a `list(string)` variable, the numbers become strings.

```console
$ echo 'convert([1, 2, 3], list(string))' | terraform console
tolist([
  "1",
  "2",
  "3",
])
$ echo 'convert("true", bool)' | terraform console
true
```

A value that cannot be converted is an error.

```console
$ echo 'convert("abc", number)' | terraform console
╷
│ Error: Invalid function argument
│
│   on <console-input> line 1:
│   (source code not available)
│
│ Invalid value for "value" parameter: a number is required.
╵
```

## `type()`: check the type of a value

You can check the type of a value with `type()`, which works only inside `terraform console`. It cannot be used in a configuration.

```console
$ echo 'type(["a", "b"])' | terraform console
tuple([
    string,
    string,
])
$ echo 'type(["a", 1])' | terraform console
tuple([
    string,
    number,
])
$ echo 'type({ name = "web", port = 80 })' | terraform console
object({
    name: string,
    port: number,
})
$ echo 'type(tolist(["a", "b"]))' | terraform console
list(string)
$ echo 'type(tomap({ name = "web" }))' | terraform console
map(string)
$ echo 'type(toset(["a"]))' | terraform console
set(string)
```

A literal written with `[...]` becomes a `tuple` even when the element types match. A literal written with `{...}` becomes an `object`. A value becomes a `list(T)` or `map(T)` when you convert it with `tolist()` or `tomap()`, when the variable's type is set to something like `list(string)` and the value is converted to that type, and when a function such as `split()` or `sort()` returns it.

## Version constraints

The versions of Terraform itself, providers, and modules are specified with version constraints. A constraint is written as a pair of a comparison operator and a version. Join multiple conditions with commas. Only a version that satisfies all of them is selected.

| How you write it | Meaning |
|---|---|
| `= 1.2.0` (or `1.2.0`) | Only that version |
| `!= 1.2.0` | Any version except that one |
| `>= 1.2.0`, `> 1.2.0` | That version or newer; newer than that version |
| `<= 1.2.0`, `< 1.2.0` | That version or older; older than that version |
| `~> 1.2` | `>= 1.2.0, < 2.0.0` (only the rightmost digit may go up) |
| `~> 1.2.3` | `>= 1.2.3, < 1.3.0` |
| `>= 1.2, < 2.0` | 1.2 or newer and older than 2.0 |

`~>` means that only the rightmost digit may go up, and it is called the "pessimistic constraint". Use it when you want to accept small updates while keeping the major version fixed. For providers, a pre-release version (such as `1.2.0-beta1`) is selected only when you name that version directly, with `=` or with no operator. `>=` and `~>` do not select it. A constraint that contains a pre-release version cannot be written in `required_version`.

### `required_version`: the version of Terraform itself

In the `required_version` of the `terraform` block, you decide which Terraform versions can run this configuration. Running it with a version outside the range is an error.

```hcl
terraform {
  required_version = ">= 99.0"
}
```

```console
$ terraform init
Initializing the backend...

╷
│ Error: Unsupported Terraform Core version
│
│   on main.tf line 2, in terraform:
│    2:   required_version = ">= 99.0"
│
│ This configuration does not support Terraform version 1.17.3. To proceed,
│ either choose another supported Terraform version or update this version
│ constraint. Version constraints are normally set for good reason, so updating
│ the constraint may lead to other errors or unexpected behavior.
╵
```

The message shows the version that is running (`1.17.3`), and the quoted line of the configuration shows the required version constraint. When a feature you used in the configuration works only on newer versions, write that version or newer in `required_version`. Then, when someone runs the configuration with an older `terraform`, it stops as a version mismatch before a confusing error can appear.

### `required_providers`: the versions of providers

The version of a provider is decided by `version` in `required_providers` ([`required_providers`: declare the providers you need](../providers/requirements.md)). If no version that matches the condition exists in the registry, `terraform init` stops.

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 99.0"
    }
  }
}
```

```console
$ terraform init
Initializing the backend...

Initializing provider plugins...
- Finding hashicorp/random versions matching "~> 99.0"...
╷
│ Error: Failed to query available provider packages
│
│ Could not retrieve the list of available versions for provider
│ hashicorp/random: no available releases match the given constraints ~> 99.0
│
│ To see which modules are currently depending on hashicorp/random and what
│ versions are specified, run the following command:
│     terraform providers
╵
```

`terraform init` decides which version to use: it picks the newest version that satisfies the constraint and records it in `.terraform.lock.hcl`. Later runs of `init` use the recorded version. [The lock file and upgrades](../providers/lock.md) covers how the lock works.

Do not over-constrain the upper limit of a version constraint. Set the lower limit to the version that contains the features you need. For the upper limit, use `~>` to stop just before the next major version, and go no further than that.
