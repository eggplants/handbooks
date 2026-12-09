# `module`: 設定を部品にまとめる

あいさつのファイルを作るモジュールを書いて、二通りの値で呼び出す。

## モジュールを書く

モジュールはディレクトリである。ルートモジュールの下に、`modules/greeting/` を作って、入力変数、リソース、出力値を書く。

```console
$ mkdir modules-demo
$ cd modules-demo
$ mkdir -p modules/greeting
```

```hcl
variable "name" {
  type        = string
  description = "Who to greet"
}

variable "prefix" {
  type    = string
  default = "Hello"
}
```

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.9"
    }
  }
}

locals {
  message = "${var.prefix}, ${var.name}!"
}

resource "local_file" "greeting" {
  filename = "${path.root}/out/${var.name}.txt"
  content  = "${local.message}\n"
}
```

```hcl
output "message" {
  value = local.message
}

output "path" {
  value = local_file.greeting.filename
}
```

モジュールの中の `path.root` はルートモジュールのディレクトリを指す。`path.module` は、そのモジュール自身のディレクトリである。ここでは、ファイルを、ルートモジュールの `out/` に書き出したいので、`path.root` を使った。

## モジュールを呼び出す

呼び出す側は `module` ブロックを書く。ブロックのラベルが呼び出しの名前になる。`source` に、モジュールの場所を書き、ほかの引数に、モジュールの入力変数の値を書く。

```hcl
module "alice" {
  source = "./modules/greeting"
  name   = "Alice"
}

module "bob" {
  source = "./modules/greeting"
  name   = "Bob"
  prefix = "Hi"
}

output "messages" {
  value = [module.alice.message, module.bob.message]
}
```

`prefix` は、`alice` では省略して、`default` の `"Hello"` を使い、`bob` では `"Hi"` を渡している。モジュールの出力値は `module.<呼び出しの名前>.<出力名>` で参照する。

```console
$ terraform init
Initializing the backend...

Initializing modules...
- bob in modules/greeting
- alice in modules/greeting

Initializing provider plugins...
- Finding hashicorp/local versions matching "~> 2.9"...
- Installing hashicorp/local v2.9.1...
- Installed hashicorp/local v2.9.1 (signed by HashiCorp)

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
```

`terraform init` は、`module` ブロックを見つけて、`Initializing modules...` に、呼び出しの名前とモジュールの場所を表示する。`source` を書き換えたり、モジュールを足したりしたら、`init` を実行し直す。

```console
$ terraform apply -auto-approve -no-color | grep -E 'Creation complete|Apply complete'
module.alice.local_file.greeting: Creation complete after 0s [id=4725e3b56967cdc964bc7f1d7ca55b00194888b3]
module.bob.local_file.greeting: Creation complete after 0s [id=39188eabbe41953cb7508e15b1c9177b5cafd73f]
Apply complete! Resources: 2 added, 0 changed, 0 destroyed.
$ ls out
Alice.txt  Bob.txt
```

リソースのアドレスには、モジュールの呼び出しが前に付く。`terraform state list` で確かめる。

```console
$ terraform state list
module.alice.local_file.greeting
module.bob.local_file.greeting
```

`module.alice.local_file.greeting` と `module.bob.local_file.greeting` は同じモジュールの同じ名前のリソースだが、別々のリソースとして管理される。

```console
$ terraform output messages
[
  "Hello, Alice!",
  "Hi, Bob!",
]
$ terraform modules

Modules declared by configuration:
.
├── "alice"[./modules/greeting]
└── "bob"[./modules/greeting]
```

`terraform modules` は、設定が呼び出しているモジュールの一覧を、木の形で示す。

モジュールの中のローカル値や変数を調べたいときは、`terraform console` に、`-scope` で、モジュールを指定する。

```console
$ echo 'local.message' | terraform console -scope=module.bob
"Hi, Bob!"
```

## 呼び出しを繰り返す

`module` ブロックにも、`count` と `for_each` が使える。使い方はリソースと同じである。キーは呼び出しのアドレスに付く。

```hcl
module "team" {
  source   = "./modules/greeting"
  for_each = toset(["Carol", "Dave"])
  name     = each.key
}

output "paths" {
  value = [for m in module.team : m.path]
}
```

モジュールの呼び出しを足したので、`terraform init` を実行し直す。

```console
$ terraform init -no-color | grep -A3 'Initializing modules'
Initializing modules...
- team in modules/greeting

Initializing provider plugins...
$ terraform plan -no-color | grep -E '^  # |^Plan:'
  # module.alice.local_file.greeting will be destroyed
  # (because local_file.greeting is not in configuration)
  # module.bob.local_file.greeting will be destroyed
  # (because local_file.greeting is not in configuration)
  # module.team["Carol"].local_file.greeting will be created
  # module.team["Dave"].local_file.greeting will be created
Plan: 2 to add, 0 to change, 2 to destroy.
```

`alice` と `bob` の呼び出しを消したので、二つのリソースは削除の計画になった。`team` の二つは、キーつきのアドレスで作られる。反映して、状態のアドレスを見る。

```console
$ terraform apply -auto-approve -no-color | grep -E 'Apply complete'
Apply complete! Resources: 2 added, 0 changed, 2 destroyed.
$ terraform state list
module.team["Carol"].local_file.greeting
module.team["Dave"].local_file.greeting
```

## プロバイダーを渡す

モジュールの中のリソースは既定ではルートモジュールの、同じ名前のプロバイダーの設定を使う。別名の設定（`alias`）を使わせるときは、`providers` 引数で、モジュールの中のプロバイダー名と、呼び出し側の設定を対応させる。次の例は呼び出し側に、`provider "local" { alias = "second" }` がある前提である。

```hcl
module "greeting" {
  source = "./modules/greeting"
  name   = "Eve"

  providers = {
    local = local.second
  }
}
```

再利用するモジュールの中には、`provider` ブロックを書かない。プロバイダーの設定は呼び出す側のルートモジュールで決める。モジュールの中に書くと、`count` や `for_each` で呼び出せなくなるなど、扱いにくくなる。

## `depends_on` と出力値

モジュール全体に `depends_on` も書ける。モジュールの中のすべてのリソースが、依存先の変更を待つ。依存先に保留中の変更があると、モジュールの中のデータソースの読み取りも、`apply` まで遅れる（[「`data`: 既存の情報を読む」](../resources/data.md)）。必要な依存は入力変数や出力値の参照で、結び付ける。

モジュールの中のリソースの属性を呼び出し側に渡せるのは、出力値だけである。呼び出し側はモジュールの中のリソースを直接参照できない。

```console
$ echo 'module.team["Carol"].local_file.greeting.filename' | terraform console
╷
│ Error: Unsupported attribute
│
│   on <console-input> line 1:
│   (source code not available)
│
│ This object does not have an attribute named "local_file".
╵
```

`module.team["Carol"].local_file...` のように、モジュールの中のリソースを、直接参照すると、エラーになる。
