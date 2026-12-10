# 変数と出力

設定を、使い回せる形にするには、値を設定の外から受け取り、中で名前を付けて使い、結果を外に返す仕組みが要る。Terraform には、その役割を担う三つのブロックがある。

| ブロック | 役割 | 参照の書き方 |
|---|---|---|
| `variable` | 入力変数。設定の外から値を受け取る | `var.name` |
| `locals` | ローカル値。式に名前を付けて、設定の中で使い回す | `local.name` |
| `output` | 出力値。設定の結果を、外に取り出す | `terraform output` や、親モジュールの `module.x.name` |

関数にたとえると、入力変数が引数で、ローカル値が関数の中の変数で、出力値が戻り値にあたる。ルートモジュール（作業ディレクトリの設定）では、入力変数は、コマンドラインやファイルから渡し、出力値は、`apply` の最後に表示して、`terraform output` で取り出す。子モジュールでは、親が `module` ブロックで入力変数を渡し、出力値を `module.<名前>.<出力名>` で受け取る（[「モジュール」](../modules/README.md)）。

三つを一緒に使った、最小の設定を動かす。

```console
$ mkdir values
$ cd values
```

```hcl
variable "name" {
  type    = string
  default = "World"
}

locals {
  greeting = "Hello, ${var.name}!"
}

output "greeting" {
  value = local.greeting
}
```

```console
$ terraform apply -auto-approve -var name=Terraform | grep -A2 '^Outputs'
Outputs:

greeting = "Hello, Terraform!"
$ terraform output
greeting = "Hello, Terraform!"
$ terraform output -raw greeting
Hello, Terraform!
```

`-var` で渡した値が `local.greeting` に入り、出力値になった。`terraform output` は、状態ファイルに記録された出力値を表示する。`-raw` を付けると、文字列を、引用符も改行も付けずに出すので、シェルの変数に代入しやすい。
