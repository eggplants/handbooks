# 式と関数

Terraform の設定の中で、値を書く場所にはリテラルだけでなく、式を書ける。式はほかのリソースの属性を参照したり、値を組み立てたり、条件で切り替えたりする。式を書くための要素は型、演算子、参照、関数である。

## 値の型

Terraform の値には、型がある。

| 型 | リテラルの例 | 説明 |
|---|---|---|
| `string` | `"hello"` | 文字列 |
| `number` | `15`、`6.5` | 数。整数と小数の区別はない |
| `bool` | `true`、`false` | 真偽値 |
| `list(T)` / `tuple` | `["a", "b"]` | 順序のある並び。`list` は、要素の型がそろっている。リテラルで書くと、要素ごとに型が決まる `tuple` になる |
| `map(T)` / `object` | `{ name = "x" }` | キーと値の対応。`map` は、値の型がそろっている。リテラルで書くと、属性ごとに型が決まる `object` になる |
| `set` | （`toset([...])` で作る） | 重複がなく、順序のない集まり |
| `null` | `null` | 値がないこと |

リストやマップは、リテラルで書くと、`tuple` や `object` として扱われる。必要な型に合わせて、自動で変換される。

## 演算子

| 種類 | 演算子 |
|---|---|
| 算術 | `+`、`-`、`*`、`/`、`%`、単項の `-` |
| 比較 | `==`、`!=`、`<`、`<=`、`>`、`>=` |
| 論理 | `&&`、`\|\|`、`!` |
| 条件 | `条件 ? 真のとき : 偽のとき` |

演算子の優先順位は一般的な言語と同じで、上から順に、単項の `-` と `!`、`*` `/` `%`、`+` `-`、比較、`==` `!=`、`&&`、`||`、条件式 `?:` である。迷うときは、かっこで囲む。

## `terraform console` で試す

式の働きは、`terraform console` で確かめるのが早い。`console` は、式を一つ入力するたびに、その値を返す。

```console
$ mkdir expr
$ cd expr
$ terraform init
Terraform initialized in an empty directory!

The directory has no Terraform configuration files. You may begin working
with Terraform immediately by creating Terraform configuration files.
```

```console
$ terraform console
> 1 + 2 * 3
7
> "Hello, ${upper("world")}!"
"Hello, WORLD!"
> 10 > 3 && "a" == "a"
true
> [for n in [1, 2, 3] : n * 10]
[
  10,
  20,
  30,
]
> exit
```

入力した式のすぐ下に、結果が表示される。`exit` か、`Ctrl+D` で終了する。

式をパイプで渡して、値を一つだけ得る使い方もできる。本書では実行例の短さのために、こちらをよく使う。

```console
$ echo '1 + 2 * 3' | terraform console
7
```

`console` は、作業ディレクトリの設定を読み込み、`var.<名前>`、`local.<名前>`、リソースの属性なども評価できる。リソースの属性は、状態ファイルにある値が使われる。まだ作っていないリソースの属性を、`apply` する前に試したいときは、`-plan` を付ける。計画した結果の状態に対して、式を評価する。

```hcl
locals {
  numbers = [1, 2, 3]
}

resource "terraform_data" "demo" {
  input = sum(local.numbers)
}
```

```console
$ echo 'terraform_data.demo.output' | terraform console -plan
(known after apply)
```

`apply` 前の値はまだ決まっていないので、`(known after apply)` と表示される。`input` が決まる式でも、`output` は、`apply` のあとに決まる。

子モジュールの中の値を調べるときは、`-scope=module.<名前>` で、評価の起点にするモジュールを指定する（[「`module`: 設定を部品にまとめる」](../modules/module.md)）。
