# 型制約とバージョン制約

制約は、設定が受け付ける範囲を、あらかじめ決めておく仕組みである。変数が受け取る値の形を決める型制約と、Terraform 本体やプロバイダーのバージョンを決めるバージョン制約がある。

## 型制約

`variable` の `type` には受け取る値の型を書く。型は次の形で書ける。

| 書き方 | 意味 |
|---|---|
| `string`、`number`、`bool` | 文字列、数、真偽値 |
| `list(T)` | 型 `T` の要素の並び |
| `set(T)` | 型 `T` の、重複のない要素の集まり |
| `map(T)` | 値の型が `T` で、キーが文字列のマップ |
| `object({ 名前 = T, ... })` | 属性ごとに型を決めた、オブジェクト |
| `tuple([T1, T2, ...])` | 要素ごとに型を決めた、並び |
| `any` | どんな型でもよい |

`type` を省くと、どんな型の値でも受け付ける。`any` と同じように見えるが、`-var` で渡す値は、`type` を省くと文字列として読まれ、`any` なら HCL の式として読まれる。入力の誤りを早く見つけられるように、`type` は書いておく。

オブジェクトの属性には `optional()` を付けて、省略できるようにできる。第 2 引数に、省略したときの既定値を書ける。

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

`port` と `tags` は書かなかったので、既定値が補われた。

値の形が型に合わないと、エラーになる。必須の属性が欠けているとき、型の違う値を渡したときを、それぞれ見る。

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

## 型の自動変換

型が少し違っても、安全に変換できる値は自動で変換される。`list(string)` の変数に、数のリストを渡すと、数が文字列に変わる。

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

変換できない値はエラーになる。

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

## `type()`: 値の型を調べる

値の型は `terraform console` の中でだけ使える `type()` で調べられる。設定の中では使えない。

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

`[...]` で書いたリテラルは要素の型がそろっていても、`tuple` になる。`{...}` で書いたリテラルは `object` になる。`list(T)` や `map(T)` の値になるのは、`tolist()` や `tomap()` で変換したときと、変数の型を `list(string)` のように決めて、その型に変換されたときのほか、`split()` や `sort()` のような関数が返したときにもなる。

## バージョン制約

Terraform 本体、プロバイダー、モジュールのバージョンは、バージョン制約で指定する。制約は比較の演算子と、バージョンの組で書く。複数の条件はカンマでつなぐ。すべてを満たすバージョンだけが選ばれる。

| 書き方 | 意味 |
|---|---|
| `= 1.2.0`（または `1.2.0`） | そのバージョンだけ |
| `!= 1.2.0` | そのバージョン以外 |
| `>= 1.2.0`、`> 1.2.0` | そのバージョン以上、そのバージョンより新しい |
| `<= 1.2.0`、`< 1.2.0` | そのバージョン以下、そのバージョンより古い |
| `~> 1.2` | `>= 1.2.0, < 2.0.0`（右端の桁だけが上がってよい） |
| `~> 1.2.3` | `>= 1.2.3, < 1.3.0` |
| `>= 1.2, < 2.0` | 1.2 以上、2.0 未満 |

`~>` は、右端の桁だけを上げてよいという意味で、「悲観的制約」と呼ばれる。メジャーバージョンを固定したまま、小さな更新を受け入れたいときに使う。プロバイダーでは、プレリリースのバージョン（`1.2.0-beta1` など）は、`=` か、演算子なしで、そのバージョンを直接指定したときだけ選ばれる。`>=` や `~>` では選ばれない。`required_version` には、プレリリースを含む制約を書けない。

### `required_version`: Terraform 本体のバージョン

`terraform` ブロックの `required_version` で、この設定を動かせる Terraform のバージョンを決める。範囲外のバージョンで実行すると、エラーになる。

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

メッセージは実行しているバージョン（`1.17.3`）を示し、引用された設定の行が、必要なバージョンの制約を示している。設定に使った機能が、新しいバージョンでしか動かないときは、`required_version` に、そのバージョン以上を書いておく。古いバージョンの `terraform` で動かしたときに、分かりにくいエラーが出る前に、バージョンの不一致として止まる。

### `required_providers`: プロバイダーのバージョン

プロバイダーのバージョンは `required_providers` の `version` で決める（[「`required_providers`: プロバイダーの要件を書く」](../providers/requirements.md)）。条件に合うバージョンが、レジストリに存在しないときは、`terraform init` が止まる。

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

どのバージョンを使うかは、`terraform init` が、制約を満たす最新のバージョンを選んで、`.terraform.lock.hcl` に記録する。次回以降の `init` は記録されたバージョンを使う。ロックの働きは[「ロックファイルとアップグレード」](../providers/lock.md)で見る。

バージョン制約は、上限を決めすぎないほうがよい。下限は、必要な機能が入ったバージョンに合わせる。上限は `~>` で、次のメジャーバージョンの手前に置く程度にする。
