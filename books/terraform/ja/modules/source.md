# `source`: モジュールの取得元

`module` ブロックの `source` はモジュールをどこから取得するかを決める。`terraform init` が、ここに書かれた場所からモジュールを取得して、`.terraform/modules/` に置く。ローカルのパスのモジュールは取得せず、元の場所のファイルをそのまま使う。

## 取得元の種類

| 取得元 | `source` の例 |
|---|---|
| ローカルのパス | `./modules/greeting`、`../shared/network` |
| Terraform Registry | `hashicorp/subnets/cidr` |
| 非公開のレジストリ | `app.example.com/acme/network/aws` |
| GitHub | `github.com/hashicorp/example` |
| Git | `git::https://example.com/network.git?ref=v1.2.0` |
| HTTP の URL | `https://example.com/network.zip` |
| S3、GCS | `s3::https://s3.amazonaws.com/bucket/network.zip` |

ローカルのパスは `./` か `../` で始める。始めずに書くと、ローカルのパスとは読まれない。表のほかの形でもなければ、エラーになる。

`version` 引数はレジストリのモジュールにだけ使える。それ以外の取得元のバージョンは `source` の中に書く（Git なら `?ref=` で、タグやブランチ、コミットを指定する）。

## Terraform Registry のモジュール

レジストリのモジュールは `<名前空間>/<名前>/<プロバイダー>` の形で書き、`version` でバージョンを決める。プロバイダーのバージョンと同じ書き方である。`hashicorp/subnets/cidr` は、リソースを作らずに、ネットワークの範囲を分割する計算だけを行うモジュールである。

```console
$ mkdir registry
$ cd registry
```

```hcl
module "subnets" {
  source  = "hashicorp/subnets/cidr"
  version = "1.0.0"

  base_cidr_block = "10.0.0.0/16"
  networks = [
    { name = "public", new_bits = 8 },
    { name = "private", new_bits = 8 },
  ]
}

output "blocks" {
  value = module.subnets.network_cidr_blocks
}
```

```console
$ terraform init -no-color | sed -n '/Initializing modules/,/Initializing provider/p'
Initializing modules...
Downloading registry.terraform.io/hashicorp/subnets/cidr 1.0.0 for subnets...
- subnets in .terraform/modules/subnets

Initializing provider plugins...
$ terraform apply -auto-approve -no-color | sed -n '/^Outputs:/,$p'
Outputs:

blocks = tomap({
  "private" = "10.0.1.0/24"
  "public" = "10.0.0.0/24"
})
```

`Downloading registry.terraform.io/hashicorp/subnets/cidr 1.0.0` が、取得である。取得したモジュールは `.terraform/modules/` に置かれる。取得した結果の一覧は `.terraform/modules/modules.json` にある。

```console
$ jq -c '.Modules[] | select(.Key != "") | {Key, Source, Version}' .terraform/modules/modules.json
{"Key":"subnets","Source":"registry.terraform.io/hashicorp/subnets/cidr","Version":"1.0.0"}
```

レジストリのモジュールは、第三者が書いたコードを、そのまま実行する。使う前に、中身と、公開している組織を確かめる。

## Git のモジュール

Git のリポジトリを `source` にするときは、`git::` に続けて、リポジトリの URL を書く。`?ref=` で、タグ、ブランチ、コミットを指定する。リポジトリの途中のディレクトリを指すときは、リポジトリの URL のあと、`?ref=` の前に、二重スラッシュ `//` で、そのパスを続ける。

手元の Git リポジトリで試す。リポジトリを用意して、`v1.0.0` のタグを付ける。

```console
$ git -C /home/alice/work/modrepo log --oneline --decorate
12c220c (HEAD -> main, tag: v1.0.0) first version
```

```console
$ mkdir /home/alice/work/git-consumer
$ cd /home/alice/work/git-consumer
```

```hcl
module "greeting" {
  source = "git::file:///home/alice/work/modrepo?ref=v1.0.0"
  name   = "Terraform"
}

output "message" {
  value = module.greeting.message
}
```

```console
$ terraform init -no-color | sed -n '/Initializing modules/,/Initializing provider/p'
Initializing modules...
Downloading git::file:///home/alice/work/modrepo?ref=v1.0.0 for greeting...
- greeting in .terraform/modules/greeting

Initializing provider plugins...
$ terraform apply -auto-approve -no-color | sed -n '/^Outputs:/,$p'
Outputs:

message = "Hello from git, Terraform!"
```

実際のチームでは `file://` ではなく、`git::https://...` や `git::ssh://...` を使う。`ref` を書かないと、リポジトリの既定のブランチの先頭が取得される。そうすると、再現できなくなるので、タグかコミットを指定する。

`source` の `ref` を書き換えたら、`terraform init` を実行し直す。リポジトリに、新しいタグを付けて、取り込む。

```console
$ sed -i 's/v1.0.0/v1.1.0/' main.tf
$ terraform init -no-color | sed -n '/Initializing modules/,/Initializing provider/p'
Initializing modules...
Downloading git::file:///home/alice/work/modrepo?ref=v1.1.0 for greeting...
- greeting in .terraform/modules/greeting

Initializing provider plugins...
$ terraform apply -auto-approve -no-color | sed -n '/^Outputs:/,$p'
Outputs:

message = "Hello again from git, Terraform!"
```

## `const` 変数で `source` を切り替える

`source` と `version` には、ふつうの変数や、リソースの属性を参照する式は書けない。設定を読み込む段階で、取得元が決まっていなければならないからである。ただし、`const = true` を付けた変数と、その変数だけから作ったローカル値は、設定を読み込む段階で値が分かるので、`source` と `version` に使える（`source` では `path.module` なども使える）。この機能は Terraform 1.15.0 で加わった。まず、`const` なしの変数を使うと、どうなるかを見る。

```console
$ cd ..
$ mkdir const
$ cd const
$ mkdir -p modules/casual modules/formal
$ echo 'output "text" { value = "hey" }' > modules/casual/main.tf
$ echo 'output "text" { value = "Good day" }' > modules/formal/main.tf
```

```hcl
variable "flavor" {
  type = string
}

module "greeting" {
  source = "./modules/${var.flavor}"
}

output "text" {
  value = module.greeting.text
}
```

```console
$ terraform init -var flavor=casual
Initializing the backend...

Initializing modules...
╷
│ Error: Unknown module source
│
│   on main.tf line 6, in module "greeting":
│    6:   source = "./modules/${var.flavor}"
│
│ Only literal values and const variables can be evaluated during init.
╵
```

変数に `const = true` を付けると、`source` に使える。

```hcl
variable "flavor" {
  type  = string
  const = true
}

module "greeting" {
  source = "./modules/${var.flavor}"
}

output "text" {
  value = module.greeting.text
}
```

`const` の変数の値は `terraform init` の時点で決まっていなければならない。`init` も、`-var`、`-var-file`、`terraform.tfvars` から、値を受け取る。

```console
$ terraform init -var flavor=casual -no-color | sed -n '/Initializing modules/,/Initializing provider/p'
Initializing modules...
- greeting in modules/casual

Initializing provider plugins...
$ terraform apply -auto-approve -var flavor=casual -no-color | sed -n '/^Outputs:/,$p'
Outputs:

text = "hey"
```

値を変えて、別のモジュールに切り替える。`terraform.tfvars` に書けば、`init` も、そのあとの `plan` や `apply` も、同じ値を使う。

```hcl
flavor = "formal"
```

```console
$ terraform init -no-color | sed -n '/Initializing modules/,/Initializing provider/p'
Initializing modules...
- greeting in modules/formal

Initializing provider plugins...
$ terraform apply -auto-approve -no-color | sed -n '/^Outputs:/,$p'
Outputs:

text = "Good day"
```

`const` の変数は `sensitive` や `ephemeral` と同時には指定できない。

```hcl
variable "flavor" {
  type      = string
  const     = true
  sensitive = true
}
```

```console
$ terraform validate -var flavor=casual
╷
│ Error: Const variable cannot be sensitive
│
│   on main.tf line 1:
│    1: variable "flavor" {
│
│ A variable that is marked as "const" cannot also be marked as "sensitive".
╵
```

`const` は、モジュールの切り替えと、バージョン指定を、変数にしたいときにだけ使う。値が `init` の時点で決まるので、設定が読みにくくなる。環境ごとの違いは通常の変数と、モジュールの入力変数で表すほうが分かりやすい。
