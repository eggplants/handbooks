# 文字列とテンプレート

文字列は設定の中でいちばんよく書く値である。ファイルの中身、タグ、コマンドの引数、どれも文字列になる。式を埋め込む補間と、条件や繰り返しを書けるテンプレートがあり、ファイルに書いたテンプレートは `templatefile()` で展開できる。

## 引用符つきの文字列

文字列は二重引用符で囲んで書く。次のエスケープシーケンスが使える。

| 書き方 | 意味 |
|---|---|
| `\n` | 改行 |
| `\t` | タブ |
| `\"` | 二重引用符 |
| `\\` | バックスラッシュ |
| `\r` | 復帰（キャリッジリターン） |
| `\uNNNN` | Unicode の文字（コードポイントを 16 進数 4 桁で書く） |
| `\UNNNNNNNN` | Unicode の文字（コードポイントを 16 進数 8 桁で書く） |
| `$${` | 文字どおりの `${`（補間にしない） |
| `%%{` | 文字どおりの `%{`（ディレクティブにしない） |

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
$ echo '"こんにちは"' | terraform console
"こんにちは"
```

## 補間

文字列の中に `${ ... }` と書くと、その中の式の値が、文字列に変換されて埋め込まれる。

```console
$ echo 'locals { name = "Terraform" }' > main.tf
$ echo '"Hello, ${local.name}! 1 + 2 = ${1 + 2}"' | terraform console
"Hello, Terraform! 1 + 2 = 3"
```

文字列に変換できない値（リストやオブジェクト）を補間すると、エラーになる。`join()` や `jsonencode()` で文字列にしてから埋め込む。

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

式が `${ ... }` だけの文字列は、`"${var.name}"` のように書かず、`var.name` と書く。引用符で囲んでも値の型は変わらないが、冗長である。

## ヒアドキュメント

複数行の文字列はヒアドキュメントで書く。`<<終端の語` で始めて、その語だけの行で終える。語は何でもよいが、`EOT` や `EOF` がよく使われる。ヒアドキュメントの中でも、`${ ... }` の補間が使える。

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

`<<-` と書くと、行頭のインデントが、いちばん浅い行にそろえて取り除かれる。コードのインデントに合わせて書きながら、文字列には余分な空白を入れたくないときに使う。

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

`plain` の各行はインデントの 4 文字を含んでいる。`indented` は、取り除かれている。

## ディレクティブ

`%{ ... }` は、文字列の中に書ける制御の構文で、`if` と `for` がある。`${ ... }` が値を埋め込むのに対し、`%{ ... }` は、文字列の組み立てを制御する。

```console
$ echo '"%{ if 1 > 0 }positive%{ else }not positive%{ endif }"' | terraform console
"positive"
$ echo '"%{ for n in [1, 2, 3] }<${n}>%{ endfor }"' | terraform console
"<1><2><3>"
```

`%{ ... }` の閉じかっこの直前に `~` を書くと、そのディレクティブのすぐあとにある空白と改行を取り除く。開きかっこの直後に書くと（`%{~ ... }`）、すぐ前にある空白と改行を取り除く。複数行のテンプレートでは、ディレクティブだけの行が空行になるのを防げる。

## `templatefile()`: ファイルに書いたテンプレート

長いテンプレートは別のファイルに書いて、`templatefile()` で展開する。第 1 引数にファイルのパス、第 2 引数にテンプレートの中で使う変数のオブジェクトを渡す。テンプレートファイルの拡張子は、`.tftpl` にする慣習がある。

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

`for` ディレクティブの行は `~` を付けたので、出力に空行を残していない。テンプレートの中では渡した変数 `hosts` を、そのまま `hosts` と書ける（`var.` などの接頭辞は付かない）。

ファイルを読むだけの `file()` は中身を展開しない。ファイルの内容を補間なしの文字列として使いたいときは、こちらを使う。

```console
$ echo 'file("hosts.tftpl")' | terraform console | head -3
<<EOT
# managed by Terraform
%{ for i, h in hosts ~}
```

## よく使う文字列関数

| 関数 | 働き | 例 |
|---|---|---|
| `format()` | 書式を指定して作る | `format("%s-%03d", "web", 7)` |
| `join()` | リストを区切り文字でつなぐ | `join("-", ["a", "b"])` |
| `split()` | 区切り文字で分けてリストにする | `split(",", "a,b,c")` |
| `replace()` | 置換する | `replace("a.b", ".", "-")` |
| `trimspace()` | 前後の空白を取り除く | `trimspace("  hi  ")` |
| `upper()`、`lower()` | 大文字、小文字にする | `upper("abc")` |
| `substr()` | 部分文字列を取り出す | `substr("terraform", 0, 4)` |
| `regex()` | 正規表現で取り出す | `regex("[0-9]+", "ab123")` |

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

関数の一覧と、書き方の全体は、[「関数」](functions.md)で扱う。
