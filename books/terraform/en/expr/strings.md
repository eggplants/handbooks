# Strings and templates

Strings are the value you write most often in a configuration: file contents, tags, and command arguments are all strings. Interpolation embeds expressions in a string, templates add conditions and loops, and a template kept in a file can be expanded with `templatefile()`.

## Quoted strings

Write a string enclosed in double quotes. These escape sequences are available.

| How you write it | Meaning |
|---|---|
| `\n` | Newline |
| `\t` | Tab |
| `\"` | Double quote |
| `\\` | Backslash |
| `\r` | Carriage return |
| `\uNNNN` | A Unicode character (write the code point as four hexadecimal digits) |
| `\UNNNNNNNN` | A Unicode character (write the code point as eight hexadecimal digits) |
| `$${` | A literal `${` (not interpolation) |
| `%%{` | A literal `%{` (not a directive) |

```console
$ mkdir strings
$ cd strings
```

```console
$ echo '"line1\nline2"' | terraform console
<<EOT
line1
line2
EOT
$ echo '"cost: $${5}"' | terraform console
"cost: ${5}"
$ echo '"héllo wörld"' | terraform console
"héllo wörld"
```

## Interpolation

If you write `${ ... }` inside a string, the value of the expression inside is converted to a string and embedded.

```console
$ echo 'locals { name = "Terraform" }' > main.tf
$ echo '"Hello, ${local.name}! 1 + 2 = ${1 + 2}"' | terraform console
"Hello, Terraform! 1 + 2 = 3"
```

If you interpolate a value that cannot be converted to a string (a list or an object), it is an error. Turn it into a string with `join()` or `jsonencode()` before embedding it.

```console
$ echo '"items: ${[1, 2]}"' | terraform console
╷
│ Error: Invalid template interpolation value
│
│   on <console-input> line 1:
│   (source code not available)
│
│ Cannot include the given value in a string template: string required, but
│ have tuple.
╵
$ echo '"items: ${join(",", [1, 2])}"' | terraform console
"items: 1,2"
```

When a string consists of nothing but `${ ... }`, write `var.name` rather than `"${var.name}"`. Putting the expression in quotes does not change the type of the value, but it is redundant.

## Heredocs

Write a multi-line string as a heredoc. Start it with `<<WORD` and end it with a line that contains only that word. Any word will do, but `EOT` and `EOF` are common. Interpolation with `${ ... }` works inside a heredoc too.

```hcl
variable "name" {
  type    = string
  default = "Terraform"
}

output "plain" {
  value = <<EOT
    Hello, ${var.name}!
    Bye.
EOT
}

output "indented" {
  value = <<-EOT
    Hello, ${var.name}!
    Bye.
  EOT
}
```

With `<<-`, the leading indentation is removed, measured against the least-indented line. Use it when you want to match the indentation of the surrounding code but keep extra whitespace out of the string.

```console
$ terraform apply -auto-approve | sed -n '/^Outputs:/,$p'
Outputs:

indented = <<EOT
Hello, Terraform!
Bye.

EOT
plain = <<EOT
    Hello, Terraform!
    Bye.

EOT
```

Each line of `plain` contains the four characters of indentation. In `indented`, they are removed.

## Directives

`%{ ... }` is a control syntax you can write inside a string, with `if` and `for`. Whereas `${ ... }` embeds a value, `%{ ... }` controls how the string is assembled.

```console
$ echo '"%{ if 1 > 0 }positive%{ else }not positive%{ endif }"' | terraform console
"positive"
$ echo '"%{ for n in [1, 2, 3] }<${n}>%{ endfor }"' | terraform console
"<1><2><3>"
```

If you write `~` immediately before the closing brace of `%{ ... }`, the whitespace and newlines right after that directive are removed. If you write it right after the opening brace (`%{~ ... }`), the whitespace and newlines right before it are removed. In a multi-line template, this keeps a line that holds only a directive from turning into a blank line.

## `templatefile()`: a template written in a file

Write a long template in a separate file and expand it with `templatefile()`. Pass the file path as the first argument and an object of the variables the template uses as the second. By convention, a template file has the extension `.tftpl`.

```text
# managed by Terraform
%{ for i, h in hosts ~}
${i + 1}. ${h.name} (${h.address})
%{ endfor ~}
total: ${length(hosts)}
```

```hcl
locals {
  hosts = [
    { name = "web", address = "10.0.0.1" },
    { name = "db", address = "10.0.0.2" },
  ]
}

output "inventory" {
  value = templatefile("${path.module}/hosts.tftpl", { hosts = local.hosts })
}
```

```console
$ terraform apply -auto-approve | sed -n '/^Outputs:/,$p'
Outputs:

inventory = <<EOT
# managed by Terraform
1. web (10.0.0.1)
2. db (10.0.0.2)
total: 2

EOT
```

Because the `for` directive lines carry `~`, they leave no blank lines in the output. Inside the template, you can write the variable you passed, `hosts`, simply as `hosts` (no prefix such as `var.`).

`file()`, which only reads a file, does not expand its contents. Use it when you want the contents of a file as a string without interpolation.

```console
$ echo 'file("hosts.tftpl")' | terraform console | head -3
<<EOT
# managed by Terraform
%{ for i, h in hosts ~}
```

## Commonly used string functions

| Function | What it does | Example |
|---|---|---|
| `format()` | Builds a string from a format specification | `format("%s-%03d", "web", 7)` |
| `join()` | Joins a list with a separator | `join("-", ["a", "b"])` |
| `split()` | Splits at a separator into a list | `split(",", "a,b,c")` |
| `replace()` | Replaces text | `replace("a.b", ".", "-")` |
| `trimspace()` | Removes leading and trailing whitespace | `trimspace("  hi  ")` |
| `upper()`, `lower()` | Converts to upper or lower case | `upper("abc")` |
| `substr()` | Extracts a substring | `substr("terraform", 0, 4)` |
| `regex()` | Extracts text with a regular expression | `regex("[0-9]+", "ab123")` |

```console
$ echo 'format("%s-%03d", "web", 7)' | terraform console
"web-007"
$ echo 'split(",", "a,b,c")' | terraform console
tolist([
  "a",
  "b",
  "c",
])
$ echo 'regex("[0-9]+", "ab123")' | terraform console
"123"
```

[Functions](functions.md) covers the full list of functions and how to write them.
