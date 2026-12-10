# `validation` / `sensitive` / `nullable`: 入力の条件を決める

入力変数には型のほかに、値が満たすべき条件と、値の扱い方を決める引数がある。

## `validation`: 値を検証する

`validation` ブロックは、`condition` が `true` になる値だけを受け付ける。`false` になると、`error_message` を添えたエラーで、その場で止まる。リソースを作り始める前に、入力の誤りを見つけられる。

```console
$ mkdir validation
$ cd validation
```

```hcl
variable "port" {
  type = number

  validation {
    condition     = var.port >= 1024 && var.port <= 65535
    error_message = "The port must be between 1024 and 65535."
  }
}

output "port" {
  value = var.port
}
```

```console
$ terraform plan -var port=80

Planning failed. Terraform encountered an error while generating this plan.

╷
│ Error: Invalid value for variable
│
│   on main.tf line 1:
│    1: variable "port" {
│     ├────────────────
│     │ var.port is 80
│
│ The port must be between 1024 and 65535.
│
│ This was checked by the validation rule at main.tf:4,3-13.
╵
```

エラーは失敗した `validation` ブロックの位置と、`error_message` を示している。`validation` ブロックは複数書ける。すべて評価され、失敗したものがすべて報告される。

文字列の形を調べるには、`can()` と `regex()` を組み合わせる。`can()` は、引数の式がエラーにならなければ `true` を返す。`regex()` は、一致しなければエラーになるので、一致の有無を調べる関数として使える。

```hcl
variable "env" {
  type = string

  validation {
    condition     = contains(["dev", "stg", "prod"], var.env)
    error_message = "env must be one of dev, stg, prod."
  }

  validation {
    condition     = can(regex("^[a-z]+$", var.env))
    error_message = "env must be lowercase letters only."
  }
}
```

```console
$ terraform plan -var env=Prod

Planning failed. Terraform encountered an error while generating this plan.

╷
│ Error: Invalid value for variable
│
│   on main.tf line 1:
│    1: variable "env" {
│     ├────────────────
│     │ var.env is "Prod"
│
│ env must be one of dev, stg, prod.
│
│ This was checked by the validation rule at main.tf:4,3-13.
╵
╷
│ Error: Invalid value for variable
│
│   on main.tf line 1:
│    1: variable "env" {
│     ├────────────────
│     │ var.env is "Prod"
│
│ env must be lowercase letters only.
│
│ This was checked by the validation rule at main.tf:9,3-13.
╵
```

二つの `validation` がどちらも失敗して、エラーが二つ出る。

`condition` の式ではその変数自身のほかに、別の変数も参照できる。複数の変数の関係を検証できる。

```hcl
variable "min" {
  type = number
}

variable "max" {
  type = number

  validation {
    condition     = var.max >= var.min
    error_message = "max must be greater than or equal to min."
  }
}
```

```console
$ terraform plan -var min=10 -var max=5

Planning failed. Terraform encountered an error while generating this plan.

╷
│ Error: Invalid value for variable
│
│   on main.tf line 5:
│    5: variable "max" {
│     ├────────────────
│     │ var.max is 5
│     │ var.min is 10
│
│ max must be greater than or equal to min.
│
│ This was checked by the validation rule at main.tf:8,3-13.
╵
```

`validation` の条件には、その変数自身（`var.<名前>`）を必ず含める。そのうえで、ほかの変数、ローカル値、データソース、リソースも参照できる。この書き方は Terraform 1.9 で加わった。作ったあとの結果や、設定の外の事情を確かめるのは、`precondition`、`postcondition`、`check` の役目である（[「`precondition` / `postcondition` / `check`: 前提と結果を確かめる」](../resources/conditions.md)）。

## `sensitive`: 値を伏せる

`sensitive = true` を付けた変数の値は `plan` や `apply` の出力で `(sensitive value)` と表示される。パスワードやトークンが、画面やログに出るのを防ぐ。

```hcl
variable "password" {
  type      = string
  sensitive = true
}

output "echo" {
  value = var.password
}
```

```console
$ terraform plan -var password=hunter2
╷
│ Error: Output refers to sensitive values
│
│   on main.tf line 6:
│    6: output "echo" {
│
│ To reduce the risk of accidentally exporting sensitive data that was intended
│ to be only internal, Terraform requires that any root module output
│ containing sensitive data be explicitly marked as sensitive, to confirm your
│ intent.
│
│ If you do intend to export this data, annotate the output value as sensitive
│ by adding the following argument:
│     sensitive = true
╵
```

ルートモジュールの出力値が機密の変数から作られているのに、`sensitive` を付けていないと、エラーになる。子モジュールの出力値では、エラーにならない。うっかり値を表示してしまうことを防ぐためである。

出力値に `sensitive = true` を付ければ、エラーはなくなる。

```hcl
variable "password" {
  type      = string
  sensitive = true
}

output "echo" {
  value     = var.password
  sensitive = true
}
```

```console
$ terraform apply -auto-approve -var password=hunter2

Changes to Outputs:
  + echo = (sensitive value)

You can apply this plan to save these new output values to the Terraform state,
without changing any real infrastructure.

Apply complete! Resources: 0 added, 0 changed, 0 destroyed.

Outputs:

echo = <sensitive>
$ terraform output
echo = <sensitive>
$ terraform output -raw echo
hunter2
```

引数なしの `terraform output` だけが `<sensitive>` と表示する。出力値の名前を指定するか、`-raw` か `-json` を付けると、値が出る。`sensitive` は、**画面とログに出さない**ための印である。値は状態ファイルに、平文で残る。

```console
$ grep -A3 '"echo"' terraform.tfstate
    "echo": {
      "value": "hunter2",
      "type": "string",
      "sensitive": true
```

状態ファイルの扱いは[「機密情報の扱い」](../secrets/README.md)で見る。

## `nullable`: `null` を受け付けるか

変数は既定では `null` を受け付ける。呼び出す側が `null` を渡すと、`default` があっても、値は `null` になる。`default` を使わせたいときは、`nullable = false` にする。`null` が渡されたら、`default` が使われる。

```hcl
variable "greeting" {
  type    = string
  default = "Hello"
}

variable "farewell" {
  type     = string
  default  = "Bye"
  nullable = false
}
```

どちらにも `null` を渡す。`null` は、`-var` では書けない（`string` の変数では文字列 `"null"` になり、`number` の変数では型のエラーになる）ので、`.tfvars` ファイルに書く。

```hcl
greeting = null
farewell = null
```

```console
$ echo 'var.greeting' | terraform console -var-file=nulls.tfvars
tostring(null)
$ echo 'var.farewell' | terraform console -var-file=nulls.tfvars
"Bye"
```

`greeting` は `null` のままで（`console` は、型のある `null` を `tostring(null)` と表示する）、`farewell` は `default` の `"Bye"` になった。モジュールを書くときは、`default` を持つ変数に `nullable = false` を付けておくと、呼び出す側が `null` を渡しても、既定の値が使われる。
