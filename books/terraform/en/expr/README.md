# Expressions and functions

Wherever a Terraform configuration takes a value, you can write an expression as well as a literal. An expression can refer to attributes of other resources, assemble values, or switch between them by a condition. The elements of an expression are types, operators, references, and functions.

## Value types

Terraform values have types.

| Type | Example literal | Description |
|---|---|---|
| `string` | `"hello"` | A string |
| `number` | `15`, `6.5` | A number. Integers and decimals are not distinguished |
| `bool` | `true`, `false` | A boolean |
| `list(T)` / `tuple` | `["a", "b"]` | An ordered sequence. All elements of a `list` have the same type. Written as a literal, it becomes a `tuple`, in which each element has its own type |
| `map(T)` / `object` | `{ name = "x" }` | A mapping of keys to values. All values of a `map` have the same type. Written as a literal, it becomes an `object`, in which each attribute has its own type |
| `set` | (created with `toset([...])`) | A collection with no duplicates and no order |
| `null` | `null` | The absence of a value |

Lists and maps written as literals are treated as a `tuple` or an `object`. They are converted automatically to fit the type that is needed.

## Operators

| Kind | Operators |
|---|---|
| Arithmetic | `+`, `-`, `*`, `/`, `%`, unary `-` |
| Comparison | `==`, `!=`, `<`, `<=`, `>`, `>=` |
| Logical | `&&`, `\|\|`, `!` |
| Conditional | `condition ? true_val : false_val` |

Operator precedence is the same as in common languages. From highest to lowest, it is unary `-` and `!`, `*` `/` `%`, `+` `-`, comparisons, `==` `!=`, `&&`, `||`, and the conditional `?:`. When in doubt, wrap the expression in parentheses.

## Try expressions in `terraform console`

The quickest way to check what an expression does is `terraform console`. Each time you enter an expression, `console` returns its value.

```console
$ mkdir expr
$ cd expr
$ terraform init
Terraform initialized in an empty directory!

The directory has no Terraform configuration files. You may begin working
with Terraform immediately by creating Terraform configuration files.
```

```console
$ terraform console
> 1 + 2 * 3
7
> "Hello, ${upper("world")}!"
"Hello, WORLD!"
> 10 > 3 && "a" == "a"
true
> [for n in [1, 2, 3] : n * 10]
[
  10,
  20,
  30,
]
> exit
```

The result appears right below the expression you entered. Exit with `exit` or `Ctrl+D`.

You can also pass an expression through a pipe and get just one value. This book often uses that form to keep the examples short.

```console
$ echo '1 + 2 * 3' | terraform console
7
```

`console` loads the configuration in the working directory, so it can also evaluate `var.<name>`, `local.<name>`, resource attributes, and so on. For resource attributes it uses the values in the state file. To try an attribute of a resource that does not exist yet, before `apply`, add `-plan`. The expression is then evaluated against the state that the plan would produce.

```hcl
locals {
  numbers = [1, 2, 3]
}

resource "terraform_data" "demo" {
  input = sum(local.numbers)
}
```

```console
$ echo 'terraform_data.demo.output' | terraform console -plan
(known after apply)
```

The value before `apply` is not decided yet, so `(known after apply)` is displayed. Even when the expression for `input` can be decided, `output` is decided only after `apply`.

To examine a value inside a child module, give `-scope=module.<name>` to choose the module that evaluation starts from ([`module`: package a configuration into reusable parts](../modules/module.md)).
