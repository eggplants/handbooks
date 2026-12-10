# 関数

関数は式の中で値を変換したり、組み立てたりする。`関数名(引数, ...)` と書く。引数はカンマで区切る。

```console
$ mkdir functions
$ cd functions
```

```console
$ echo 'max(5, 12, 9)' | terraform console
12
$ echo 'upper("terraform")' | terraform console
"TERRAFORM"
```

Terraform に組み込まれた関数は、利用者が増やせない。自分で関数を定義する構文はない。必要な処理は組み込みの関数を組み合わせるか、プロバイダーが提供する関数を使う。

## 関数の種類

組み込み関数は働きごとに分類されている。よく使うものを、表にまとめる。

| 種類 | 関数の例 |
|---|---|
| 数値 | `abs`、`ceil`、`floor`、`max`、`min`、`parseint`、`pow`、`sum` |
| 文字列 | `format`、`join`、`split`、`replace`、`trimspace`、`upper`、`lower`、`substr`、`regex`、`startswith` |
| コレクション | `length`、`concat`、`merge`、`lookup`、`keys`、`values`、`flatten`、`distinct`、`zipmap`、`contains`、`slice`、`sort` |
| エンコード | `jsonencode`、`jsondecode`、`yamlencode`、`yamldecode`、`base64encode`、`base64decode`、`urlencode` |
| ファイルシステム | `file`、`fileexists`、`fileset`、`filebase64`、`templatefile`、`dirname`、`basename`、`abspath` |
| 日時 | `timestamp`、`timeadd`、`formatdate` |
| ハッシュと暗号 | `md5`、`sha256`、`filesha256`、`bcrypt`、`uuid` |
| IP ネットワーク | `cidrhost`、`cidrnetmask`、`cidrsubnet`、`cidrsubnets` |
| 型変換 | `tostring`、`tonumber`、`tobool`、`tolist`、`toset`、`tomap`、`try`、`can`、`coalesce`、`sensitive`、`nonsensitive`、`convert` |

全部を覚える必要はない。やりたい処理の名前で、公式のドキュメントの関数の一覧を探せば、見つかることが多い。`terraform console` で、引数と結果を確かめてから、設定に書く。

## よく使う関数の例

コレクションの関数は変数の値を整形するときによく使う。

```console
$ echo 'merge({ a = 1, b = 2 }, { b = 3, c = 4 })' | terraform console
{
  "a" = 1
  "b" = 3
  "c" = 4
}
$ echo 'lookup({ a = 1 }, "z", 0)' | terraform console
0
$ echo 'flatten([[1, 2], [3], []])' | terraform console
[
  1,
  2,
  3,
]
$ echo 'zipmap(["a", "b"], [1, 2])' | terraform console
{
  "a" = 1
  "b" = 2
}
```

`merge()` は、同じキーがあれば、あとの引数の値を採用する。`lookup()` は、マップからキーで値を引き、キーがなければ第 3 引数の既定値を返す。

エンコードの関数は設定の中で、ほかの形式のデータを組み立てるときに使う。

```console
$ echo 'jsonencode({ name = "web", ports = [80, 443], tls = true })' | terraform console
"{\"name\":\"web\",\"ports\":[80,443],\"tls\":true}"
$ echo 'jsondecode("{\"a\": [1, 2]}").a[1]' | terraform console
2
$ echo 'base64encode("Hello")' | terraform console
"SGVsbG8="
```

IP アドレスの計算はネットワークの構成を設定に書くときに使う。`cidrsubnet(親の範囲, 追加するビット数, 番号)` で、親の範囲を分割した、`番号` 番目（0 から数える）の範囲を得る。

```console
$ echo 'cidrsubnet("10.0.0.0/16", 8, 2)' | terraform console
"10.0.2.0/24"
$ echo 'cidrhost("10.0.2.0/24", 5)' | terraform console
"10.0.2.5"
```

ハッシュは、内容が変わったことを検出するのに使う。ファイルの中身が変わったときだけ、リソースを作り直させたいなら、`filesha256()` の結果を、`triggers_replace` などに渡す。

```console
$ echo 'sha256("hello")' | terraform console
"2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
```

## 引数をリストから展開する

リストの中身を、関数の引数に展開するには、リストの後ろに `...` を付ける。`max()` のように、可変個の引数を受け取る関数に、リストを渡すときに使う。

```console
$ echo 'max([4, 9, 2]...)' | terraform console
9
```

## `try()` と `can()`: エラーになる式を扱う

`try()` は、引数の式を前から順に評価して、最初にエラーにならなかった値を返す。省略できる属性を、既定値つきで読むときに使う。`can()` は、式がエラーにならなければ `true` を返す。値の形の検査に使う（[「`validation` / `sensitive` / `nullable`: 入力の条件を決める」](../values/validation.md)）。

```console
$ echo 'try({ a = 1 }.b, "fallback")' | terraform console
"fallback"
$ echo 'can(tonumber("abc"))' | terraform console
false
$ echo 'coalesce("", null, "default")' | terraform console
"default"
```

`coalesce()` は、空文字列と `null` を飛ばして、最初に見つかった値を返す。

`try()` は、設定の誤りも隠してしまう。値の中の属性名や、マップのキー、関数名の綴りを間違えても、`try()` の中なら、エラーにならずに既定値が返る。存在しない変数やリソースへの参照と、リソースのスキーマにない属性名は、`try()` の中でもエラーになる。使うのは、値が無いことが、正常な場合に限る。

## `convert()`: 型を指定して変換する

`tostring()` や `toset()` のように型ごとに用意された関数のほかに、型を引数で指定して変換する `convert()` がある。第 2 引数には `variable` の `type` に書くのと同じ、型の式を書く。

```console
$ echo 'convert("12", number)' | terraform console
12
$ echo 'convert(["a", "b", "a"], set(string))' | terraform console
toset([
  "a",
  "b",
])
$ echo 'convert({ name = "web" }, object({ name = string, port = optional(number, 80) }))' | terraform console
{
  "name" = "web"
  "port" = 80
}
```

三つ目の例のように、`object` の型に `optional()` を使うと、足りない属性に、既定値を補える。型の書き方は[「型制約とバージョン制約」](constraints.md)で扱う。

## プロバイダーが提供する関数

プロバイダーも関数を提供できる。プロバイダーの関数は `provider::<プロバイダー名>::<関数名>()` の形で呼ぶ。使う前に、`required_providers` で、プロバイダーを宣言する。たとえば `time` プロバイダーには、日時の文字列を解析する関数がある。

```hcl
terraform {
  required_providers {
    time = {
      source  = "hashicorp/time"
      version = "~> 0.14"
    }
  }
}
```

```console
$ terraform init | grep -E 'Installing|Installed'
- Installing hashicorp/time v0.14.2...
- Installed hashicorp/time v0.14.2 (signed by HashiCorp)
$ echo 'provider::time::rfc3339_parse("2026-12-02T10:30:00Z").weekday_name' | terraform console
"Wednesday"
$ echo 'provider::time::rfc3339_parse("2026-12-02T10:30:00Z").unix' | terraform console
1796207400
```

Terraform に組み込みの `terraform` プロバイダーも、関数を持つ。ただし、`required_providers` に、`terraform.io/builtin/terraform` を宣言しないと、使えない。

```hcl
terraform {
  required_providers {
    terraform = {
      source = "terraform.io/builtin/terraform"
    }
  }
}
```

```console
$ echo 'provider::terraform::encode_expr({ a = 1, b = ["x"] })' | terraform console
<<EOT
{
  a = 1
  b = ["x"]
}
EOT
```

`encode_expr()` は、値を、Terraform の式の文字列にする。`encode_tfvars()` と `decode_tfvars()` は `.tfvars` 形式の文字列と値を、相互に変換する。
