# ブロックと引数の書き方

HCL の文は引数とブロックの二種類だけである。引数は名前に式の値を結び付ける。ブロックは引数や、別のブロックを入れる入れ物である。

![resource ブロックを例に、ブロックの種類、ラベル、引数、入れ子のブロック、本体を、番号つきの注釈で示した図](../images/block.svg)

## 引数

引数は `名前 = 式` の形で書く。右辺の式は値の形によって、次のように書ける。

```hcl
name    = "greeting"                  # 文字列
length  = 2                           # 数
enabled = true                        # 真偽値
tags    = ["a", "b"]                  # リスト
labels  = { env = "dev", team = "x" } # マップ（オブジェクト）
parent  = null                        # 値なし
```

`terraform console` に式を渡すと、値を確かめられる。使い方は[「式と関数」](../expr/README.md)で見る。ここでは、式を一つずつ渡して、返ってきた値を見る。

```console
$ mkdir syntax
$ cd syntax
$ echo '"greeting"' | terraform console
"greeting"
$ echo '2' | terraform console
2
$ echo 'true' | terraform console
true
$ echo '["a", "b"]' | terraform console
[
  "a",
  "b",
]
$ echo '{ env = "dev", team = "x" }' | terraform console
{
  "env" = "dev"
  "team" = "x"
}
$ echo 'null' | terraform console
null
```

リストと、マップ（オブジェクト）は、複数行で返ってくる。値の型は `type()` で確かめられる。`type()` は `terraform console` だけで使える関数で、設定には書けない。

```console
$ echo 'type(["a", "b"])' | terraform console
tuple([
    string,
    string,
])
$ echo 'type({ env = "dev", team = "x" })' | terraform console
object({
    env: string,
    team: string,
})
$ echo 'type([1, "a"])' | terraform console
tuple([
    number,
    string,
])
```

`["a", "b"]` の型は `list` ではなく `tuple` と表示される。`[...]` と `{...}` で書いた値は書いたとおりの `tuple` と `object` として評価される。引数が `list(string)` や `map(string)` を求めていれば、Terraform が自動で変換して渡す。型の種類と変換の規則は、[「型制約とバージョン制約」](../expr/constraints.md)で扱う。

## ブロック

ブロックは種類と、ラベルと、波かっこで囲んだ本体からなる。

```hcl
resource "local_file" "greeting" {
  filename = "greeting.txt"
  content  = "hello\n"
}
```

`resource` が種類で、`"local_file"` と `"greeting"` がラベルである。ラベルの数はブロックの種類ごとに決まっている。

| ブロックの種類 | ラベルの数 | ラベルの意味 |
|---|---|---|
| `resource`、`data` | 2 | リソースの種類、設定の中での名前 |
| `variable`、`output`、`module`、`provider` | 1 | 名前 |
| `terraform`、`locals` | 0 | なし |

`resource "local_file" "greeting"` のように、種類と名前を並べたものは、設定の中でそのリソースを指す名前になる。`local_file.greeting` と書けば、ほかのブロックからこのリソースを参照できる。

ブロックの中に、別のブロックを入れられる。`lifecycle` ブロックがその例である。

```hcl
resource "terraform_data" "a" {
  input = "x"

  lifecycle {
    prevent_destroy = true
  }
}
```

引数と、入れ子のブロックは、書き方が違い、取り違えるとエラーになる。`lifecycle` は、`=` を付けない、入れ子のブロックである。`=` を付けて書くと、`lifecycle` という名前の引数を書いたことになる。

```hcl
resource "terraform_data" "a" {
  input = "x"

  lifecycle = {
    prevent_destroy = true
  }
}
```

```console
$ terraform validate
╷
│ Error: Unsupported argument
│
│   on main.tf line 4, in resource "terraform_data" "a":
│    4:   lifecycle = {
│
│ An argument named "lifecycle" is not expected here.
╵
```

引数かブロックかは、そのリソースやブロックの種類が決めている。プロバイダーのドキュメントの、引数の一覧（Argument Reference）に、入れ子のブロックを取るかどうかが書かれている。`terraform providers schema -json` を使えば、手元のプロバイダーの定義を、コマンドで調べられる（[「リソースとデータソース」](../resources/README.md)）。

## コメント

設定にはコメントを書ける。

```hcl
# 行末までがコメント
// これも行末までがコメント
/* 複数行にまたがる
   コメント */
```

`#` が慣習の書き方で、`terraform fmt` は、コメントの書き方を変えない。

## 名前の付け方

リソースや変数に付ける名前（識別子）には、文字（英字のほか、日本語などの文字も使える）、数字、アンダースコア（`_`）、ハイフン（`-`）が使え、数字とハイフンから始めることはできない。大文字と小文字は区別される。慣習としてはアンダースコアで区切った小文字にする。

`source`、`version`、`count`、`for_each`、`depends_on`、`providers`、`ignore_nested_deprecations`、`lifecycle`、`locals`、`provider`、`_` は、`module` ブロックの中で特別な意味を持つ。モジュールの入力変数にこの名前を付けると、呼び出す側が値を渡せなくなるので、変数の名前には使えない。

```hcl
variable "count" {}
```

```console
$ terraform validate
╷
│ Error: Invalid variable name
│
│   on main.tf line 1, in variable "count":
│    1: variable "count" {}
│
│ The variable name "count" is reserved due to its special meaning inside
│ module blocks.
╵
```

## 名前の付いた値への参照

式の中ではほかのブロックで宣言した値を、名前で参照できる。

| 書き方 | 参照するもの |
|---|---|
| `random_pet.name.id` | リソース `random_pet.name` の属性 `id` |
| `data.local_file.motd.content` | データソースの属性 |
| `var.name` | 入力変数 |
| `local.name` | ローカル値 |
| `module.network.id` | モジュール `network` の出力値 |
| `each.key`、`each.value` | `for_each` の、いま処理している要素 |
| `count.index` | `count` の、いま処理している番号 |
| `self` | プロビジョナー、`postcondition`、`action_trigger` の `condition`（`before_create` を除く）の中での、そのリソース自身 |
| `path.module`、`path.root`、`path.cwd` | モジュール、ルートモジュール、作業ディレクトリのパス |
| `terraform.workspace` | 選んでいるワークスペースの名前 |

`path` と `terraform` で始まる参照は `terraform console` で値を確かめられる。

```console
$ echo 'path.module' | terraform console
"."
$ echo 'path.cwd' | terraform console
"/home/alice/work/syntax"
$ echo 'terraform.workspace' | terraform console
"default"
```

`path.module` は、その式を書いたファイルがあるディレクトリで、ルートモジュールでは `.` になる。`path.root` は、ルートモジュールのディレクトリである。`path.cwd` は、`terraform` を実行したディレクトリで、実行する場所によって値が変わる。設定と同じ場所のファイルを指すときは、`path.module` を使う。

## JSON で書く

`.tf.json` ファイルに、同じ設定を JSON で書ける。HCL と JSON は、書き方が違うだけで、意味は同じである。プログラムで設定を生成するときに使う。

```hcl
resource "terraform_data" "json" {
  input = "from JSON"
}
```

この HCL は次の JSON と同じ意味になる。

```json
{
  "resource": {
    "terraform_data": {
      "json": {
        "input": "from JSON"
      }
    }
  }
}
```

```console
$ terraform plan

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  + create

Terraform will perform the following actions:

  # terraform_data.a will be created
  + resource "terraform_data" "a" {
      + id     = (known after apply)
      + input  = "x"
      + output = (known after apply)
    }

  # terraform_data.json will be created
  + resource "terraform_data" "json" {
      + id     = (known after apply)
      + input  = "from JSON"
      + output = (known after apply)
    }

Plan: 2 to add, 0 to change, 0 to destroy.

───────────────────────────────────────────────────────────────────────────────

Note: You didn't use the -out option to save this plan, so Terraform can't
guarantee to take exactly these actions if you run "terraform apply" now.
```

`.tf.json` のリソースが `.tf` のリソースと一緒に、計画に出る。ただし、人が読み書きする設定は、HCL で書く。JSON には HCL のようなコメントの構文がなく（`"//"` という名前のプロパティが、コメントとして無視される）、`terraform fmt` も書式を整えない。
