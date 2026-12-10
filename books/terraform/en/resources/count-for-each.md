# `count` / `for_each`: create several of the same thing

Sometimes you want several resources with similar configurations without writing them out one after another. If you write `count` or `for_each` on a resource, a single `resource` block can create several instances.

![count tells instances apart by the numbers 0, 1, and 2, and for_each tells them apart by key names. When you remove the first element, count shifts the remaining numbers, while for_each affects only the removed element](../images/count-for-each.svg)

## `count`: create a given number

Write the number to create in `count`. Instances are told apart by numbers starting at 0. In an expression, `count.index` refers to the index being processed.

```console
$ mkdir by-count
$ cd by-count
```

```hcl
locals {
  names = ["alpha", "beta", "gamma"]
}

resource "terraform_data" "item" {
  count = length(local.names)
  input = local.names[count.index]
}
```

```console
$ terraform apply -auto-approve | grep -E 'Creation complete|Apply complete'
terraform_data.item[1]: Creation complete after 0s [id=0208273f-3d83-f587-b473-8a4151245360]
terraform_data.item[0]: Creation complete after 0s [id=314f737e-d68d-ea59-2716-fb4edd103841]
terraform_data.item[2]: Creation complete after 0s [id=b3c39a69-88d5-0180-9c7a-022b88eee134]
Apply complete! Resources: 3 added, 0 changed, 0 destroyed.
```

You point to an instance with an address that has an index, such as `terraform_data.item[0]`. If you refer to `terraform_data.item` alone, you get a list of all the instances. With `[*]` (the splat expression), you can pull out an attribute of all the instances as a list.

```console
$ echo 'terraform_data.item[1].output' | terraform console
"beta"
$ echo 'terraform_data.item[*].output' | terraform console
[
  "alpha",
  "beta",
  "gamma",
]
```

With `count`, an instance is tied to a position in the list. If you remove the first element of the list, the positions of the remaining elements each shift by one.

```diff
 locals {
-  names = ["alpha", "beta", "gamma"]
+  names = ["beta", "gamma"]
 }
```

```console
$ terraform plan -no-color | grep -E '^  # |^Plan:'
  # terraform_data.item[0] will be updated in-place
  # terraform_data.item[1] will be updated in-place
  # terraform_data.item[2] will be destroyed
  # (because index [2] is out of range for count)
Plan: 0 to add, 2 to change, 1 to destroy.
```

We removed only `"alpha"`, yet the plan rewrites the `input` of `item[0]` and `item[1]` and deletes `item[2]` at the end. `item[0]` is simply seen as the position that held `alpha` now holding `beta`. If the rewrite is the kind that forces a replacement of the resource, unrelated elements are replaced too.

## `for_each`: create one per element

Pass a map or a set of strings to `for_each`. Instances are told apart by the map's keys or by the strings in the set. In an expression, `each.key` and `each.value` refer to the element being processed. For a set, `each.key` and `each.value` are the same value.

```console
$ cd ..
$ mkdir by-for-each
$ cd by-for-each
```

```hcl
locals {
  names = toset(["alpha", "beta", "gamma"])
}

resource "terraform_data" "item" {
  for_each = local.names
  input    = each.value
}
```

You point to an instance with an address that has a key, such as `terraform_data.item["alpha"]`. Apply this configuration with `terraform init` and `terraform apply` first, then check it with `terraform console`.

```console
$ echo 'terraform_data.item["beta"].output' | terraform console
"beta"
$ echo 'keys(terraform_data.item)' | terraform console
[
  "alpha",
  "beta",
  "gamma",
]
```

Let's remove the first `"alpha"` in the same way.

```diff
 locals {
-  names = toset(["alpha", "beta", "gamma"])
+  names = toset(["beta", "gamma"])
 }
```

```console
$ terraform plan -no-color | grep -E '^  # |^Plan:'
  # terraform_data.item["alpha"] will be destroyed
  # (because key ["alpha"] is not in for_each map)
Plan: 0 to add, 0 to change, 1 to destroy.
```

Only the instance for the removed `"alpha"` is a target for deletion, and the other instances are left alone. This is because instances are tied to keys, not to positions.

If you pass a map, you can use the keys and the values separately.

```hcl
resource "local_file" "files" {
  for_each = {
    "a.txt" = "first"
    "b.txt" = "second"
  }

  filename = "${path.module}/${each.key}"
  content  = each.value
}
```

## Choosing between them

If elements may be added or removed, use `for_each`. If the elements have names (keys), the remaining elements are unaffected even when the order changes or an element in the middle is removed.

Use `count` when you create the same thing a given number of times, and when you switch whether a resource is created at all. With `count = 0` the resource is not created, and with `count = 1` one is created.

```hcl
resource "local_file" "debug" {
  count = var.debug ? 1 : 0

  filename = "${path.module}/debug.txt"
  content  = "debug mode\n"
}
```

You cannot write `count` and `for_each` on the same resource at the same time.

## What you can pass to `for_each`

What you can pass to `for_each` is a map or a set of strings. You cannot pass a list. Passing a list causes an error.

```console
$ cd ..
$ mkdir list-error
$ cd list-error
```

```hcl
resource "terraform_data" "item" {
  for_each = ["alpha", "beta"]
  input    = each.value
}
```

```console
$ terraform plan
╷
│ Error: Invalid for_each argument
│
│   on main.tf line 2, in resource "terraform_data" "item":
│    2:   for_each = ["alpha", "beta"]
│
│ The given "for_each" argument value is unsuitable: the "for_each" argument
│ must be a map, or set of strings, and you have provided a value of type
│ tuple.
╵
```

The error points out that the value passed is of type `tuple`. Use `toset()` to convert the list into a set. A set removes duplicate elements, so if the list has duplicates, they are merged into one.

Another condition is that the value of `for_each` (the set of keys) must be known at the time of the plan. If you use a value that is known only after `apply` as a key, the number of instances cannot be decided, so it is an error. In addition, a sensitive value, or a value derived from one, cannot be used in `for_each`, because it could be exposed as an instance key.

```hcl
resource "random_pet" "name" {
  count = 2
}

resource "terraform_data" "item" {
  for_each = toset(random_pet.name[*].id)
  input    = each.value
}
```

```console
$ terraform plan

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  + create

Terraform planned the following actions, but then encountered a problem:

  # random_pet.name[0] will be created
  + resource "random_pet" "name" {
      + id        = (known after apply)
      + length    = 2
      + separator = "-"
    }

  # random_pet.name[1] will be created
  + resource "random_pet" "name" {
      + id        = (known after apply)
      + length    = 2
      + separator = "-"
    }

Plan: 2 to add, 0 to change, 0 to destroy.
╷
│ Error: Invalid for_each argument
│
│   on main.tf line 6, in resource "terraform_data" "item":
│    6:   for_each = toset(random_pet.name[*].id)
│     ├────────────────
│     │ random_pet.name is tuple with 2 elements
│
│ The "for_each" set includes values derived from resource attributes that
│ cannot be determined until apply, and so Terraform cannot determine the full
│ set of keys that will identify the instances of this resource.
│
│ When working with unknown values in for_each, it's better to use a map value
│ where the keys are defined statically in your configuration and where only
│ the values contain apply-time results.
│
│ Alternatively, you could use the -target planning option to first apply only
│ the resources that the for_each value depends on, and then apply a second
│ time to fully converge.
╵
```

As the error recommends, make the keys values that are decided inside the configuration, and put values decided after creation on the value side of the map. With a `for` expression ([Conditional expressions, `for` expressions, splat expressions, and `dynamic` blocks](../expr/loops.md)), build a map keyed by index.

```hcl
resource "random_pet" "name" {
  count = 2
}

resource "terraform_data" "item" {
  for_each = { for i, p in random_pet.name : "pet-${i}" => p.id }
  input    = each.value
}
```

```console
$ terraform plan -no-color | grep -E '^  # |^Plan:'
  # random_pet.name[0] will be created
  # random_pet.name[1] will be created
  # terraform_data.item["pet-0"] will be created
  # terraform_data.item["pet-1"] will be created
Plan: 4 to add, 0 to change, 0 to destroy.
```

The keys (`"pet-0"` and `"pet-1"`) are decided from `count`, so they are known at the time of the plan. The value `p.id` is decided after `apply`.
