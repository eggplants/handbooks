# `locals` / `output`: 式に名前を付ける、結果を返す

## `locals`: ローカル値

`locals` ブロックは式に名前を付ける。同じ式を何度も書かずに済み、式の意味を名前で伝えられる。参照は `local.<名前>` と書く（ブロックの名前は `locals` で複数形、参照は `local` で単数形である）。

```console
$ mkdir locals
$ cd locals
```

```hcl
variable "project" {
  type    = string
  default = "demo"
}

variable "env" {
  type    = string
  default = "dev"
}

locals {
  prefix = "${var.project}-${var.env}"
  common_tags = {
    Project = var.project
    Env     = var.env
  }
  bucket_name = "${local.prefix}-assets"
}

output "bucket_name" {
  value = local.bucket_name
}

output "tags" {
  value = local.common_tags
}
```

```console
$ terraform apply -auto-approve | sed -n '/^Outputs:/,$p'
Outputs:

bucket_name = "demo-dev-assets"
tags = {
  "Env" = "dev"
  "Project" = "demo"
}
```

`locals` ブロックは一つの設定に何個書いてもよい。ローカル値はほかのローカル値を参照できる（`bucket_name` が `local.prefix` を使っている）。参照の順序は書いた順ではなく、依存関係で決まる。ただし、お互いを参照し合う循環があると、エラーになる。

ローカル値は変数と違って、設定の外から値を渡せない。計算の途中結果や、複数の場所で使う値に使う。使いすぎると、値の出どころを追いにくくなる。一度しか使わない式は、使う場所に直接書くほうが読みやすい。

## `output`: 出力値

`output` ブロックは設定の結果を外に返す。ルートモジュールでは `apply` の最後に表示され、`terraform output` で取り出せる。子モジュールでは、親が `module.<名前>.<出力名>` で受け取る。

```hcl
variable "name" {
  type    = string
  default = "world"
}

output "greeting" {
  description = "The greeting message."
  value       = "Hello, ${var.name}!"
}

output "info" {
  value = {
    name   = var.name
    length = length(var.name)
  }
}
```

```console
$ terraform apply -auto-approve | sed -n '/^Outputs:/,$p'
Outputs:

greeting = "Hello, world!"
info = {
  "length" = 5
  "name" = "world"
}
```

`output` ブロックの引数は次のとおりである。

| 引数 | 働き |
|---|---|
| `value` | 返す値（必須） |
| `description` | 出力値の説明 |
| `sensitive` | `true` にすると、画面で値を伏せる |
| `deprecated` | 非推奨にして、子モジュールの出力なら、呼び出し側に警告を出す（ルートモジュールの出力には付けられない） |
| `type` | 値の型を指定する |
| `precondition` | 出力する前に確かめる条件（[「`precondition` / `postcondition` / `check`: 前提と結果を確かめる」](../resources/conditions.md)） |
| `depends_on` | 出力が依存するものを明示する |
| `ephemeral` | `true` にすると、値を状態ファイルに記録しない。子モジュールの出力にだけ使える（[「機密情報の扱い」](../secrets/README.md)） |

## `terraform output` で取り出す

`terraform output` は、状態ファイルに記録された出力値を表示する。引数なしではすべての出力値を表示する。名前を指定すると、その値だけを表示する。

```console
$ terraform output
greeting = "Hello, world!"
info = {
  "length" = 5
  "name" = "world"
}
$ terraform output greeting
"Hello, world!"
```

`-raw` は、文字列の値を、引用符なしで出す。`-json` は、JSON で出す。スクリプトで使うときに便利である。

```console
$ terraform output -raw greeting
Hello, world!
$ terraform output -json info
{"length":5,"name":"world"}
$ terraform output -json info | jq -r .length
5
```

`-raw` は、文字列、数値、真偽値のような、単純な型の値にだけ使える。リストやオブジェクトに使うとエラーになる。

```console
$ terraform output -raw info
╷
│ Error: Unsupported value for raw output
│
│ The -raw option only supports strings, numbers, and boolean values, but
│ output value "info" is object.
│
│ Use the -json option for machine-readable representations of output values
│ that have complex types.
╵
```

出力値は `apply` のあとにだけ更新される。`terraform plan` で値を変えても、`apply` するまで、`terraform output` の結果は変わらない。
