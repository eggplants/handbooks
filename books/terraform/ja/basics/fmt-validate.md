# `terraform fmt` / `terraform validate`: 書いた設定を整えて確かめる

設定ファイルは、人が読み書きするものなので、書式のそろい具合と、書いた内容の正しさを、実行の前に確かめておきたい。`terraform fmt` は書式を整え、`terraform validate` は文法と内部の整合を確かめる。どちらもネットワークの先やクラウドの状態を調べず、手元のファイルだけで完結するので、エディターの保存時や CI でも気軽に実行できる。

## `terraform fmt`: 書式を整える

字下げや `=` の位置がそろっていない設定を用意する。

```console
$ cd hello
```

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
    local = {
      source  = "hashicorp/local"
      version = "~> 2.9"
    }
  }
}

resource "random_pet" "name" {
length=2
  separator   =   "_"
}

resource "local_file" "greeting" {
    filename = "${path.module}/greeting.txt"
  content = "Hello, ${random_pet.name.id}!\n"
}
```

何も変えずに差分を見るには、`-diff` と `-write=false` を付ける。`-diff` は外部の `diff` コマンドを呼ぶので、`PATH` に `diff` が要る。

```console
$ terraform fmt -diff -write=false
main.tf
--- old/main.tf
+++ new/main.tf
@@ -12,11 +12,11 @@
 }

 resource "random_pet" "name" {
-length=2
-  separator   =   "_"
+  length    = 2
+  separator = "_"
 }

 resource "local_file" "greeting" {
-    filename = "${path.module}/greeting.txt"
-  content = "Hello, ${random_pet.name.id}!\n"
+  filename = "${path.module}/greeting.txt"
+  content  = "Hello, ${random_pet.name.id}!\n"
 }
```

`-` の行が今の書き方、`+` の行が整えた書き方である。字下げは 2 スペースにそろい、連続する属性の `=` はブロックの中で縦にそろう。`=` の後ろの空白は一つになり、前の空白は `=` をそろえる分だけになる。中心は空白の整理で、属性の順序は入れ替えない。ただし、`"${var.x}"` から `${}` を外して `var.x` にしたり、`type = "string"` を `type = string` にしたりといった、式の書き換えもする。

何も付けずに実行すると、ファイルを書き換えて、書き換えたファイルの名前を表示する。

```console
$ terraform fmt
main.tf
$ terraform fmt
```

整った状態で実行し直すと、何も表示されない。書き換えたファイルがなかったからである。

`terraform fmt` は、作業ディレクトリの `.tf`、`.tfvars`、`.tftest.hcl`、`.tfmock.hcl`、`.tfquery.hcl` を対象にする。サブディレクトリも含めるには `-recursive` を付ける。JSON 形式のファイル（`.tf.json` など）は書き換えない。

CI で、整っていないファイルがあれば失敗させたいときは、`-check` を付ける。整っていないファイルの名前を表示し、終了コード 3 で終わる。

```console
$ terraform fmt -check; echo $?
main.tf
3
```

## `terraform validate`: 設定を確かめる

`terraform validate` は、設定が文法として正しく、参照や型が矛盾していないことを確かめる。プロバイダーの情報を使うので、先に `terraform init` を済ませる。実行していないと、次のように、プロバイダーが足りないと言われる。

```console
$ terraform validate
╷
│ Error: Missing required provider
│
│ This configuration requires provider registry.terraform.io/hashicorp/local,
│ but that provider isn't available. You may be able to install it
│ automatically by running:
│   terraform init
╵
╷
│ Error: Missing required provider
│
│ This configuration requires provider registry.terraform.io/hashicorp/random,
│ but that provider isn't available. You may be able to install it
│ automatically by running:
│   terraform init
╵
```

状態やバックエンドが要らないなら、`init` に `-backend=false` を付けて、`validate` の準備だけを整えられる。

```console
$ terraform init -backend=false
Initializing provider plugins...
- Finding hashicorp/random versions matching "~> 3.9"...
- Finding hashicorp/local versions matching "~> 2.9"...
- Installing hashicorp/local v2.9.1...
- Installed hashicorp/local v2.9.1 (signed by HashiCorp)
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (signed by HashiCorp)

Terraform has created a lock file .terraform.lock.hcl to record the provider
selections it made above. Include this file in your version control repository
so that Terraform can guarantee to make the same selections by default when
you run "terraform init" in the future.

Terraform has been successfully initialized!

You may now begin working with Terraform. Try running "terraform plan" to see
any changes that are required for your infrastructure. All Terraform commands
should now work.

If you ever set or change modules or backend configuration for Terraform,
rerun this command to reinitialize your working directory. If you forget, other
commands will detect it and remind you to do so if necessary.
$ terraform validate
Success! The configuration is valid.
```

`Success!` は、確かめた範囲に問題がなかったことを示す。

間違いがあると、場所と理由を出して止まる。参照の綴りを間違えてみる。

```console
$ terraform validate
╷
│ Error: Reference to undeclared resource
│
│   on main.tf line 21, in resource "local_file" "greeting":
│   21:   content  = "Hello, ${random_pet.nmae.id}!\n"
│
│ A managed resource "random_pet" "nmae" has not been declared in the root
│ module.
╵
```

エラーは `main.tf` の 21 行目で、宣言していないリソースを参照していると言っている。存在する属性の綴りを間違えたときは、近い名前を提案してくれる。

```console
$ terraform validate
╷
│ Error: Unsupported attribute
│
│   on main.tf line 21, in resource "local_file" "greeting":
│   21:   content  = "Hello, ${random_pet.name.idd}!\n"
│
│ This object has no argument, nested block, or exported attribute named "idd".
│ Did you mean "id"?
╵
```

型の間違いと、必須の引数の書き忘れも見つかる。

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
    local = {
      source  = "hashicorp/local"
      version = "~> 2.9"
    }
  }
}

resource "random_pet" "name" {
  length = "two"
}

resource "local_file" "greeting" {
  content = "Hello"
}
```

```console
$ terraform validate
╷
│ Error: Incorrect attribute value type
│
│   on main.tf line 15, in resource "random_pet" "name":
│   15:   length = "two"
│
│ Inappropriate value for attribute "length": a number is required.
╵
╷
│ Error: Missing required argument
│
│   on main.tf line 18, in resource "local_file" "greeting":
│   18: resource "local_file" "greeting" {
│
│ The argument "filename" is required, but no definition was found.
╵
```

エラーは複数あれば、まとめて報告される。ただし、構文エラーがあると、ほかの検査に進まず、構文エラーだけが先に出る。エディターや CI から使うなら、`-json` を付けると、機械が読める形で出る。

```console
$ terraform validate -json | jq -c '{valid, error_count, diagnostics: [.diagnostics[] | {severity, summary}]}'
{"valid":false,"error_count":2,"diagnostics":[{"severity":"error","summary":"Incorrect attribute value type"},{"severity":"error","summary":"Missing required argument"}]}
```

## `validate` が確かめないこと

`validate` は、外の世界を調べない（例外は、バックエンドが HCP Terraform で、必須の `const` 変数に値を渡していないときである。このときは、ワークスペースの変数を取得しにいく）。設定の文法は正しくても、実行すると失敗する設定は書ける。たとえば、存在しないファイルを読むデータソースである。

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.9"
    }
  }
}

data "local_file" "motd" {
  filename = "${path.module}/motd.txt"
}
```

```console
$ terraform validate
Success! The configuration is valid.
$ terraform plan
data.local_file.motd: Reading...

Planning failed. Terraform encountered an error while generating this plan.

╷
│ Error: Read local file data source error
│
│   with data.local_file.motd,
│   on main.tf line 10, in data "local_file" "motd":
│   10: data "local_file" "motd" {
│
│ The file at given path cannot be read.
│
│ +Original Error: open ./motd.txt: no such file or directory
╵
```

`validate` は通り、`plan` が、ファイルを読もうとして失敗する。ファイルが存在するかどうかは、設定の外の事情だからである。`plan` は、設定本体については、実行の途中で `validate` と同じ確認を含んでいる。テストファイル（`*.tftest.hcl`）の検査は含まないので、テストファイルの誤りは、`validate` だけが見つける。

実行の前に確かめることを順に並べると、次のようになる。

1. `terraform fmt -check`: 書式がそろっているか
2. `terraform validate`: 文法と参照が正しいか
3. `terraform plan`: 外の世界を含めて、実行できるか

`terraform validate` は、`-var` と `-var-file` も受け付ける。`plan` と違って、普通の変数には値を要求しない。渡した値も普通の変数の検証には使われないので、`validation` ブロックの条件は評価されない。値を渡す必要が出てくるのは、設定を読み込む前に値が決まっていなければならない変数だけである（[「`variable`: 入力を受け取る」](../values/variable.md)）。
