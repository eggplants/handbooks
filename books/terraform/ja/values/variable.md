# `variable`: 入力を受け取る

`variable` ブロックは、設定が外から受け取る値を宣言する。宣言した名前は設定の中で `var.<名前>` として参照できる。

## 宣言する

```console
$ mkdir var
$ cd var
```

```hcl
variable "name" {
  type        = string
  description = "Who to greet"
}

output "greeting" {
  value = "Hello, ${var.name}!"
}
```

`name` には `default` がないので、値を渡さずに実行すると、`terraform` は値を尋ねる。尋ねるときは、`description` の文を表示する。

```console
$ terraform plan
var.name
  Who to greet

  Enter a value: World


Changes to Outputs:
  + greeting = "Hello, World!"

You can apply this plan to save these new output values to the Terraform state,
without changing any real infrastructure.

───────────────────────────────────────────────────────────────────────────────

Note: You didn't use the -out option to save this plan, so Terraform can't
guarantee to take exactly these actions if you run "terraform apply" now.
```

質問には、人が答えなければならない。質問を出せない環境（CI など）では、`-input=false` を付けて、質問をやめさせる。値がなければ、エラーで止まる。

```console
$ terraform plan -input=false
╷
│ Error: No value for required variable
│
│   on main.tf line 1:
│    1: variable "name" {
│
│ The root module input variable "name" is not set, and has no default value.
│ Use a -var or -var-file command line argument to provide a value for this
│ variable.
╵
```

値はコマンドラインの `-var` でも渡せる。`-var` を含む渡し方の一覧と優先順位は、[「変数の値の渡し方と優先順位」](passing.md)で見る。

```console
$ terraform plan -var name=Terra | grep greeting
  + greeting = "Hello, Terra!"
```

## 引数

`variable` ブロックに書ける引数は次のとおりである。

| 引数 | 働き |
|---|---|
| `type` | 受け取る値の型。値は、この型に変換される |
| `default` | 値が渡されなかったときの値。書くと、変数は省略できる |
| `description` | 変数の説明。質問や、ドキュメントに使われる |
| `validation` | 値が満たすべき条件（[「`validation` / `sensitive` / `nullable`: 入力の条件を決める」](validation.md)） |
| `sensitive` | `true` にすると、計画や出力で値を伏せる |
| `nullable` | `false` にすると、`null` が渡されたときに `default` を使う（`default` がなければエラーになる） |
| `ephemeral` | `true` にすると、値を状態ファイルや計画に記録しない（[「機密情報の扱い」](../secrets/README.md)） |
| `deprecated` | 非推奨にして、値が渡されたときに警告を出す |
| `const` | `true` にすると、設定を読み込む段階で使える変数になる |

`type` を省くと、どんな型の値でも受け付ける。入力のミスを早く見つけられるように、`type` は書いておく。型の書き方は[「型制約とバージョン制約」](../expr/constraints.md)で扱う。

`-var` で渡す値は、`type` が `string`、`number`、`bool` のとき、または `type` を省いたときは、書いたとおりのリテラルとして扱われる（`type` を省いた変数には、文字列が渡る）。`list`、`map`、`object` のような複合型や `any` のときは、HCL の式として読まれる。

```console
$ terraform plan -var 'name=["a"]' | grep greeting
  + greeting = "Hello, [\"a\"]!"
```

`name` は `string` なので、`["a"]` は、角かっこと引用符を含んだ、5 文字の文字列である。

## `deprecated`: 変数をやめていく

使わなくなる予定の変数には、`deprecated` に、移行先を案内する文を書く。値が渡されると、その文が警告として出る。

```hcl
variable "name" {
  type        = string
  description = "Who to greet"
}

variable "old" {
  type       = string
  default    = "x"
  deprecated = "Use name instead."
}

output "greeting" {
  value = "Hello, ${var.name}!"
}
```

```console
$ terraform plan -var name=Terra -var old=y | grep -B2 -A12 Warning
state, without changing any real infrastructure.
╷
│ Warning: Deprecated variable got a value
│
│   on main.tf line 9, in variable "old":
│    6: variable "old" {
│    7:   type       = string
│    8:   default    = "x"
│    9:   deprecated = "Use name instead."
│
│ Use name instead.
╵

─────────────────────────────────────────────────────────────────────────────
```

警告は `deprecated` の文を、そのまま伝えている。値を渡さなければ、警告は出ない。モジュールの入力変数に付けると、モジュールを呼び出す側に、警告が出る。

## `const`: 読み込みの前に値が要る変数

`module` ブロックの `source` のように、設定を読み込む段階で値が決まっていなければならない場所がある。そこに変数を使うには、変数に `const = true` を付ける。`const` の変数は、`terraform init` の時点で値が決まっていなければならないので、`init` にも `-var` で値を渡す。使い方は[「`source`: モジュールの取得元」](../modules/source.md)で見る。

## 変数の名前の規則

変数の名前には、リソースと同じ識別子の規則が使える。ただし、`source` や `count` など、`module` ブロックで特別な意味を持つ名前は、使えない（[「ブロックと引数の書き方」](../config/syntax.md)）。
