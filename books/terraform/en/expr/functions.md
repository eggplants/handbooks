# Functions

A function transforms or assembles values inside an expression. Write it as `function_name(argument, ...)`. Separate the arguments with commas.

```console
$ mkdir functions
$ cd functions
```

```console
$ echo 'max(5, 12, 9)' | terraform console
12
$ echo 'upper("terraform")' | terraform console
"TERRAFORM"
```

You cannot add to the functions built into Terraform. There is no syntax for defining your own function. For the processing you need, combine the built-in functions or use functions that a provider offers.

## Kinds of functions

The built-in functions are grouped by what they do. The table lists the commonly used ones.

| Kind | Example functions |
|---|---|
| Numeric | `abs`, `ceil`, `floor`, `max`, `min`, `parseint`, `pow`, `sum` |
| String | `format`, `join`, `split`, `replace`, `trimspace`, `upper`, `lower`, `substr`, `regex`, `startswith` |
| Collection | `length`, `concat`, `merge`, `lookup`, `keys`, `values`, `flatten`, `distinct`, `zipmap`, `contains`, `slice`, `sort` |
| Encoding | `jsonencode`, `jsondecode`, `yamlencode`, `yamldecode`, `base64encode`, `base64decode`, `urlencode` |
| Filesystem | `file`, `fileexists`, `fileset`, `filebase64`, `templatefile`, `dirname`, `basename`, `abspath` |
| Date and time | `timestamp`, `timeadd`, `formatdate` |
| Hash and crypto | `md5`, `sha256`, `filesha256`, `bcrypt`, `uuid` |
| IP network | `cidrhost`, `cidrnetmask`, `cidrsubnet`, `cidrsubnets` |
| Type conversion | `tostring`, `tonumber`, `tobool`, `tolist`, `toset`, `tomap`, `try`, `can`, `coalesce`, `sensitive`, `nonsensitive`, `convert` |

You do not need to memorize them all. Searching the function list in the official documentation by the name of what you want to do usually finds the right one. Check the arguments and the result in `terraform console` before you write them into a configuration.

## Examples of commonly used functions

Collection functions are often used to reshape the values of variables.

```console
$ echo 'merge({ a = 1, b = 2 }, { b = 3, c = 4 })' | terraform console
{
  "a" = 1
  "b" = 3
  "c" = 4
}
$ echo 'lookup({ a = 1 }, "z", 0)' | terraform console
0
$ echo 'flatten([[1, 2], [3], []])' | terraform console
[
  1,
  2,
  3,
]
$ echo 'zipmap(["a", "b"], [1, 2])' | terraform console
{
  "a" = 1
  "b" = 2
}
```

`merge()` takes the value from the later argument when a key appears in more than one. `lookup()` looks up a value in a map by key and returns the default given as the third argument if the key is absent.

Encoding functions are used to build data in other formats inside a configuration.

```console
$ echo 'jsonencode({ name = "web", ports = [80, 443], tls = true })' | terraform console
"{\"name\":\"web\",\"ports\":[80,443],\"tls\":true}"
$ echo 'jsondecode("{\"a\": [1, 2]}").a[1]' | terraform console
2
$ echo 'base64encode("Hello")' | terraform console
"SGVsbG8="
```

IP address calculations are used when you write a network layout into a configuration. `cidrsubnet(parent range, bits to add, N)` splits the parent range and returns the `N`-th range (counting from 0).

```console
$ echo 'cidrsubnet("10.0.0.0/16", 8, 2)' | terraform console
"10.0.2.0/24"
$ echo 'cidrhost("10.0.2.0/24", 5)' | terraform console
"10.0.2.5"
```

Hashes are used to detect that content has changed. If you want a resource to be replaced only when the contents of a file change, pass the result of `filesha256()` to something like `triggers_replace`.

```console
$ echo 'sha256("hello")' | terraform console
"2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
```

## Expand a list into arguments

To expand the contents of a list into the arguments of a function, add `...` after the list. Use it when you pass a list to a function that accepts a variable number of arguments, such as `max()`.

```console
$ echo 'max([4, 9, 2]...)' | terraform console
9
```

## `try()` and `can()`: handle expressions that fail

`try()` evaluates its argument expressions in order and returns the first value that does not produce an error. Use it to read an optional attribute with a default. `can()` returns `true` if the expression does not produce an error. Use it to check the shape of a value ([`validation` / `sensitive` / `nullable`: set conditions on input](../values/validation.md)).

```console
$ echo 'try({ a = 1 }.b, "fallback")' | terraform console
"fallback"
$ echo 'can(tonumber("abc"))' | terraform console
false
$ echo 'coalesce("", null, "default")' | terraform console
"default"
```

`coalesce()` skips empty strings and `null` and returns the first value it finds.

`try()` also hides mistakes in the configuration. Even if you misspell the name of an attribute inside a value, a key of a map, or the name of a function, inside `try()` the default value is returned without an error. A reference to a variable or resource that does not exist, or an attribute name that is not in the resource's schema, is still an error inside `try()`. Use it only where the absence of a value is normal.

## `convert()`: convert to a specified type

Besides the functions prepared for each type, such as `tostring()` and `toset()`, `convert()` converts to a type that you give as an argument. For the second argument, write a type expression, the same as what you write in the `type` of a `variable`.

```console
$ echo 'convert("12", number)' | terraform console
12
$ echo 'convert(["a", "b", "a"], set(string))' | terraform console
toset([
  "a",
  "b",
])
$ echo 'convert({ name = "web" }, object({ name = string, port = optional(number, 80) }))' | terraform console
{
  "name" = "web"
  "port" = 80
}
```

As the third example shows, using `optional()` in an `object` type fills in a default for a missing attribute. [Type constraints and version constraints](constraints.md) covers how to write types.

## Functions that providers offer

Providers can offer functions too. You call a provider's function in the form `provider::<provider name>::<function name>()`. Before you use it, declare the provider in `required_providers`. For example, the `time` provider has a function that parses a date-time string.

```hcl
terraform {
  required_providers {
    time = {
      source  = "hashicorp/time"
      version = "~> 0.14"
    }
  }
}
```

```console
$ terraform init | grep -E 'Installing|Installed'
- Installing hashicorp/time v0.14.2...
- Installed hashicorp/time v0.14.2 (signed by HashiCorp)
$ echo 'provider::time::rfc3339_parse("2026-12-02T10:30:00Z").weekday_name' | terraform console
"Wednesday"
$ echo 'provider::time::rfc3339_parse("2026-12-02T10:30:00Z").unix' | terraform console
1796207400
```

The `terraform` provider built into Terraform also has functions. However, you cannot use them unless you declare `terraform.io/builtin/terraform` in `required_providers`.

```hcl
terraform {
  required_providers {
    terraform = {
      source = "terraform.io/builtin/terraform"
    }
  }
}
```

```console
$ echo 'provider::terraform::encode_expr({ a = 1, b = ["x"] })' | terraform console
<<EOT
{
  a = 1
  b = ["x"]
}
EOT
```

`encode_expr()` turns a value into a string of a Terraform expression. `encode_tfvars()` and `decode_tfvars()` convert between a string in `.tfvars` format and a value.
