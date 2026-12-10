# Conditional expressions, `for` expressions, splat expressions, and `dynamic` blocks

You may want to switch a value by a condition, build one collection from the elements of another, or write blocks of the same shape over and over. To keep a configuration short, use four syntaxes: conditional expressions, `for` expressions, splat expressions, and `dynamic` blocks.

![A conditional expression picks one of two values, a for expression builds an output collection from an input collection, and a splat expression pulls out only an attribute from a list of objects](../images/expressions.svg)

## Conditional expressions

Write `condition ? true_val : false_val`. If the condition is `true`, the result is the first value, and if it is `false`, the second.

```console
$ mkdir loops
$ cd loops
```

```console
$ echo 'true ? "yes" : "no"' | terraform console
"yes"
$ echo '5 > 10 ? "big" : "small"' | terraform console
"small"
```

The two values must have the same type, or types that can be converted to a common type. If they cannot be converted, it is an error.

```console
$ echo 'true ? [1] : { a = 1 }' | terraform console
╷
│ Error: Inconsistent conditional result types
│
│   on <console-input> line 1:
│   (source code not available)
│
│ The true and false result expressions must have consistent types. The 'true'
│ value is tuple, but the 'false' value is object.
╵
```

A conditional expression is often used in the form `count = var.enabled ? 1 : 0`, which switches whether a resource is created ([`count` / `for_each`: create several of the same thing](../resources/count-for-each.md)). For a default used when a value is `null`, `coalesce()` is shorter than a conditional expression. What `try()` replaces with a default is an expression that fails, not a `null` ([Functions](functions.md)).

## `for` expressions

A `for` expression transforms each element of a list or map to build a new list or map. The outer brackets decide the type of the result: enclosed in `[`, it becomes a list (`tuple`), and enclosed in `{`, a map (`object`).

```console
$ echo '[for s in ["a", "b", "c"] : upper(s)]' | terraform console
[
  "A",
  "B",
  "C",
]
$ echo '{for s in ["a", "b", "c"] : s => upper(s)}' | terraform console
{
  "a" = "A"
  "b" = "B"
  "c" = "C"
}
```

When the input is a map, write `for k, v in ...` to receive the key and the value. When the input is a list, `for i, s in ...` receives the index and the element.

```console
$ echo '{for k, v in { a = 1, b = 2 } : k => v * 10}' | terraform console
{
  "a" = 10
  "b" = 20
}
$ echo '[for i, s in ["x", "y"] : "${i}:${s}"]' | terraform console
[
  "0:x",
  "1:y",
]
```

If you add `if` at the end, only the elements that satisfy the condition are kept.

```console
$ echo '[for n in [1, 2, 3, 4, 5] : n if n % 2 == 1]' | terraform console
[
  1,
  3,
  5,
]
```

When you build a map, producing the same key twice is an error. To gather the elements whose keys collide into a list, add `...` after the value expression.

```console
$ echo '{for s in ["apple", "avocado", "banana"] : substr(s, 0, 1) => s}' | terraform console
╷
│ Error: Duplicate object key
│
│   on <console-input> line 1:
│   (source code not available)
│
│ Two different items produced the key "a" in this 'for' expression. If
│ duplicates are expected, use the ellipsis (...) after the value expression to
│ enable grouping by key.
╵
$ echo '{for s in ["apple", "avocado", "banana"] : substr(s, 0, 1) => s...}' | terraform console
{
  "a" = [
    "apple",
    "avocado",
  ]
  "b" = [
    "banana",
  ]
}
```

`for` expressions are often used to build the map you pass to `for_each` ([`count` / `for_each`: create several of the same thing](../resources/count-for-each.md)).

## Splat expressions

When you have created several instances of a resource with `count`, you may want to gather the same attribute from all of them into a list. The splat expression `[*]` pulls the same attribute out of each element of a list. A resource created with `for_each` is a map, so `[*]` cannot be used on it directly. Use `values(RESOURCE)[*].attribute` or a `for` expression.

```console
$ echo '[{ name = "web", port = 80 }, { name = "db", port = 5432 }][*].name' | terraform console
[
  "web",
  "db",
]
```

The result is the same as writing `[for x in list : x.name]` with a `for` expression. The splat expression is shorter.

If you apply a splat expression to a value that is not a list, the value is treated as a list with one element. Applied to `null`, it gives an empty list. That makes it convenient for passing an optional value as the input of a `for` expression.

```console
$ echo '{ name = "web" }[*].name' | terraform console
[
  "web",
]
$ echo 'null[*].name' | terraform console
[]
```

The older syntax `.*` (`list.*.name`) also works. When you write something new, use `[*]`.

## `dynamic` blocks

Some resources let you write any number of blocks with the same name. When the number of blocks changes with variables or data, generate the blocks with a `dynamic` block.

The `archive_file` data source of the `archive` provider bundles several files into one zip by repeating the `source` block. Written out block by block, it looks like this.

```hcl
data "archive_file" "bundle" {
  type        = "zip"
  output_path = "${path.module}/bundle.zip"

  source {
    filename = "a.txt"
    content  = "alpha"
  }

  source {
    filename = "b.txt"
    content  = "beta"
  }
}
```

Adding a block every time you add a file is tedious. Let's generate the blocks from a map instead.

```console
$ mkdir dynamic
$ cd dynamic
```

```hcl
terraform {
  required_providers {
    archive = {
      source  = "hashicorp/archive"
      version = "~> 2.8"
    }
  }
}

variable "files" {
  type = map(string)
  default = {
    "a.txt" = "alpha"
    "b.txt" = "beta"
    "c.txt" = "gamma"
  }
}

data "archive_file" "bundle" {
  type        = "zip"
  output_path = "${path.module}/bundle.zip"

  dynamic "source" {
    for_each = var.files

    content {
      filename = source.key
      content  = source.value
    }
  }
}
```

```console
$ terraform apply -auto-approve | tail -2

Apply complete! Resources: 0 added, 0 changed, 0 destroyed.
$ python3 -m zipfile -l bundle.zip
File Name                                             Modified             Size
a.txt                                          1980-00-00 00:00:00            5
b.txt                                          1980-00-00 00:00:00            4
c.txt                                          1980-00-00 00:00:00            5
```

A `dynamic` block is written as follows.

- `dynamic "<block name>"` specifies the kind of block to generate.
- Pass the collection to generate the blocks from to `for_each`.
- Inside the `content` block, write the body of the block to generate.
- The current element is referred to through a variable with the same name as the kind of block being generated (here, `source`): `source.key` and `source.value`. If you write the `iterator` argument, you can change this name.

A `dynamic` block makes a configuration harder to follow. Use it only when the number of blocks really does change with variables or data. A fixed number of blocks is easier to read when you write them out as they are.

What `dynamic` can generate is the ordinary blocks that a resource or data source has. Blocks for meta-arguments, such as `lifecycle`, cannot be generated, because Terraform reads them before it evaluates expressions.

```hcl
resource "terraform_data" "x" {
  dynamic "lifecycle" {
    for_each = [1]

    content {
      prevent_destroy = true
    }
  }
}
```

```console
$ terraform validate
╷
│ Error: Unsupported block type
│
│   on main.tf line 2, in resource "terraform_data" "x":
│    2:   dynamic "lifecycle" {
│
│ Blocks of type "lifecycle" are not expected here.
╵
```
