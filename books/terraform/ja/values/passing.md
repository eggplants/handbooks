# 変数の値の渡し方と優先順位

ルートモジュールの入力変数にはいくつかの方法で値を渡せる。同じ変数に複数の方法で値を渡したときは、優先順位の高いほうが使われる。

![変数の値の渡し方を、優先順位の低い順に並べた図。default、環境変数 TF_VAR_、terraform.tfvars、auto.tfvars、-var-file と -var の順で、下にいくほど優先される](../images/variable-precedence.svg)

| 順位 | 渡し方 | 備考 |
|---|---|---|
| 1（低い） | `default` | 宣言に書いた既定値 |
| 2 | 環境変数 `TF_VAR_<名前>` | シェルから渡す |
| 3 | `terraform.tfvars`、`terraform.tfvars.json` | 作業ディレクトリに置くと自動で読む。同じ変数が両方にあれば、`.json` のほうが勝つ |
| 4 | `*.auto.tfvars`、`*.auto.tfvars.json` | 同上。ファイル名の辞書順に読む |
| 5（高い） | `-var-file=...`、`-var name=value` | コマンドラインに書いた順に読む。あとのものが勝つ |

順位が一つ違うだけで、最終的に使われる値が変わる。一つずつ足しながら、値がどう変わるかを見る。

## 順位を確かめる

```console
$ mkdir precedence
$ cd precedence
```

```hcl
variable "name" {
  type    = string
  default = "from-default"
}
```

`terraform console` に式を渡すと、`var.name` の値が分かる。`console` も、`plan` と同じ方法で変数の値を受け取る。まず、何も渡さないとき。

```console
$ echo 'var.name' | terraform console
"from-default"
```

環境変数 `TF_VAR_name` で渡す。名前は変数名の前に `TF_VAR_` を付ける。

```console
$ echo 'var.name' | TF_VAR_name=from-env terraform console
"from-env"
```

`terraform.tfvars` を作ると、環境変数より優先される。

```hcl
name = "from-tfvars"
```

```console
$ echo 'var.name' | TF_VAR_name=from-env terraform console
"from-tfvars"
```

`*.auto.tfvars` は、`terraform.tfvars` よりあとに読まれる。

```hcl
name = "from-auto-tfvars"
```

```console
$ echo 'var.name' | terraform console
"from-auto-tfvars"
```

`-var-file` で、名前を指定したファイルを読ませる。自動では読まれない名前のファイルも使える。

```hcl
name = "from-var-file"
```

```console
$ echo 'var.name' | terraform console -var-file=prod.tfvars
"from-var-file"
```

最後に、`-var` を足す。

```console
$ echo 'var.name' | terraform console -var-file=prod.tfvars -var name=from-cli
"from-cli"
```

`-var` と `-var-file` はコマンドラインに書いた順に読まれる。同じ変数を何度も渡したときは、最後に書いたものが勝つ。

```console
$ echo 'var.name' | terraform console -var name=first -var name=second
"second"
```

## 変数定義ファイルの書き方

`.tfvars` ファイルは `名前 = 値` を並べただけの、HCL の簡単な形式である。`variable` や `resource` のようなブロックは書けない。値は HCL の式として書けるが、関数の呼び出しと、ほかの値への参照は書けない。

```hcl
name = "from-complex"
tags = ["a", "b"]
sizes = {
  small = 1
  large = 10
}
```

文字列以外の型は `variable` の `type` に合う形で書く。

```hcl
variable "name" {
  type    = string
  default = "from-default"
}

variable "tags" {
  type    = list(string)
  default = []
}

variable "sizes" {
  type    = map(number)
  default = {}
}
```

```console
$ echo 'var.sizes.large' | terraform console -var-file=complex.tfvars
10
$ echo 'length(var.tags)' | terraform console -var-file=complex.tfvars
2
```

同じ内容を JSON で書くこともできる。ファイル名は `.tfvars.json` で終える。`terraform.tfvars.json` と `*.auto.tfvars.json` は `.tfvars` と同じように自動で読まれる。ツールが生成した値を渡すときに便利である。

```json
{
  "name": "from-json",
  "tags": ["x"]
}
```

```console
$ echo 'var.name' | terraform console -var-file=generated.tfvars.json
"from-json"
```

## 環境変数と複合型

環境変数の値は、変数の型が `string` のときは、そのまま文字列になる。`list` や `map` のような型のときは、HCL の式として読まれる。シェルの引用符に注意して書く。

```console
$ echo 'var.tags' | TF_VAR_tags='["env-a","env-b"]' terraform console
tolist([
  "env-a",
  "env-b",
])
```

`-var` も同じで、複合型は HCL の式を書く。

## 宣言していない変数の値

`variable` で宣言していない名前の値を渡したときの扱いは、渡し方で異なる。`-var` は、エラーにする。`.tfvars` ファイルは警告にとどめる。環境変数は無視される。

```console
$ echo 'var.name' | terraform console -var nope=1
╷
│ Error: Value for undeclared variable
│
│ A variable named "nope" was assigned on the command line, but the root module
│ does not declare a variable of that name. To use this value, add a "variable"
│ block to the configuration.
╵
```

```hcl
nope = 1
```

```console
$ echo 'var.name' | terraform console -var-file=extra.tfvars
╷
│ Warning: Value for undeclared variable
│
│ The root module does not declare a variable named "nope" but a value was
│ found in file "extra.tfvars". If you meant to use this value, add a
│ "variable" block to the configuration.
│
│ To silence these warnings, use TF_VAR_... environment variables to provide
│ certain "global" settings to all configurations in your organization. To
│ reduce the verbosity of these warnings, use the -compact-warnings option.
╵

"from-auto-tfvars"
```

`.tfvars` ファイルの場合に警告で済ませるのは、一つのファイルを複数の設定で共有できるようにするためである。

## どれを使うか

- 環境ごとに変わる値は `prod.tfvars`、`dev.tfvars` のようにファイルを分け、`-var-file` で選ぶ。ファイルはバージョン管理に入れて、レビューできる。
- 自動で読ませたい、その作業ディレクトリ固有の値は `terraform.tfvars` に書く。
- 認証情報のように、ファイルに残したくない値は、環境変数で渡す。ただし、環境変数の値もプロセスの環境として、ほかのプロセスから見えうる。守り方は[「機密情報の扱い」](../secrets/README.md)で見る。
- CI から一時的に値を渡すときは、`-var` を使う。コマンドラインはプロセスの一覧に載るので、秘密の値には向かない。
