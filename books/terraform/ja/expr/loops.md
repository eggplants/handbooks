# 条件式、`for` 式、スプラット式、`dynamic` ブロック

値を条件で切り替える、コレクションの各要素から別のコレクションを作る、同じ形のブロックを繰り返し書く。設定を短く保つには、条件式、`for` 式、スプラット式、`dynamic` ブロックの四つの構文を使う。

![条件式は二つの値から一つを選び、for 式は入力のコレクションから出力のコレクションを作り、スプラット式はオブジェクトのリストから属性だけを取り出す](../images/expressions.svg)

## 条件式

`条件 ? 真のとき : 偽のとき` と書く。条件が `true` なら前の値、`false` なら後ろの値になる。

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

二つの値は、同じ型か、共通の型に変換できる型でなければならない。変換できないときは、エラーになる。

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

条件式はリソースを作るかどうかを切り替える `count = var.enabled ? 1 : 0` の形でよく使う（[「`count` / `for_each`: 同じものを複数作る」](../resources/count-for-each.md)）。値が `null` のときの既定値には、条件式を書かずに、`coalesce()` を使うほうが短くなる。`try()` が既定値に替えるのは、`null` ではなく、エラーになる式である（[「関数」](functions.md)）。

## `for` 式

`for` 式はリストやマップの各要素を変換して、新しいリストやマップを作る。外側のかっこが結果の型を決める。`[` で囲むとリスト（`tuple`）、`{` で囲むとマップ（`object`）になる。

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

マップを入力にしたときは、`for k, v in ...` と書いて、キーと値を受け取る。リストを入力にしたときは、`for i, s in ...` で、番号と要素を受け取る。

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

`if` を末尾に付けると、条件に合う要素だけを残す。

```console
$ echo '[for n in [1, 2, 3, 4, 5] : n if n % 2 == 1]' | terraform console
[
  1,
  3,
  5,
]
```

マップを作るとき、同じキーが二つ以上できると、エラーになる。キーが重なる要素を、リストにまとめたいときは、値の式のあとに `...` を付ける。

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

`for_each` に渡すマップを作るときに、`for` 式をよく使う（[「`count` / `for_each`: 同じものを複数作る」](../resources/count-for-each.md)）。

## スプラット式

リソースを `count` で複数作ったとき、全インスタンスの同じ属性を、リストに集めたいことがある。スプラット式 `[*]` はリストの各要素から、同じ属性を取り出す。`for_each` で作ったリソースはマップなので、`[*]` は直接は使えない。`values(リソース)[*].属性` か、`for` 式を使う。

```console
$ echo '[{ name = "web", port = 80 }, { name = "db", port = 5432 }][*].name' | terraform console
[
  "web",
  "db",
]
```

`for` 式で、`[for x in list : x.name]` と書くのと同じ結果になる。スプラット式のほうが短い。

スプラット式はリストではない値に使うと、要素が 1 個のリストとして扱う。`null` に使うと、空のリストになる。そのため、省略できる値を、`for` 式の入力に渡すときに便利である。

```console
$ echo '{ name = "web" }[*].name' | terraform console
[
  "web",
]
$ echo 'null[*].name' | terraform console
[]
```

古い書き方の `.*`（`list.*.name`）も動く。新しく書くときは、`[*]` を使う。

## `dynamic` ブロック

リソースによっては、同じ名前のブロックを、何個でも書けるものがある。ブロックの数が、変数やデータで変わるときは、`dynamic` ブロックで、ブロックを生成する。

`archive` プロバイダーの `archive_file` データソースは `source` ブロックを繰り返し書くことで、複数のファイルを一つの zip にまとめる。ブロックを書き並べると、次のようになる。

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

ファイルを増やすたびにブロックを書き足すのは、手間がかかる。これを、マップから生成する。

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

`dynamic` ブロックの書き方は次のとおりである。

- `dynamic "ブロックの名前"` で、生成するブロックの種類を指定する。
- `for_each` に、ブロックを生成する元のコレクションを渡す。
- `content` ブロックの中に、生成するブロックの中身を書く。
- 生成するブロックの種類と同じ名前の変数（ここでは `source`）で、現在の要素を参照する。`source.key` と `source.value` である。`iterator` 引数を書くと、この名前を変えられる。

`dynamic` ブロックを使うと、設定の見通しは悪くなる。ブロックの数が本当に変数やデータで変わるときだけ使う。固定の数のブロックは、そのまま書くほうが読みやすい。

`dynamic` で生成できるのは、リソースやデータソースが持つ、ふつうのブロックである。`lifecycle` のようなメタ引数のブロックは、Terraform が式を評価する前に読むので、生成できない。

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
