# `lifecycle`: 作り直しと削除の振る舞いを変える

リソースの作成、更新、削除の振る舞いは、プロバイダーが決める。`lifecycle` ブロックはその振る舞いのうち、作り直しの順番、削除の可否、変更の扱いを、設定の側から調整する。

| 引数 | 働き |
|---|---|
| `create_before_destroy` | 作り直すとき、新しいものを先に作る |
| `prevent_destroy` | 削除する計画が出たら、エラーで止める |
| `ignore_changes` | 指定した引数の差を、無視する |
| `replace_triggered_by` | 指定したリソースが変わったときに、作り直す |
| `destroy` | `false` にすると、削除せずに、管理だけをやめる |
| `action_trigger` | リソースの変更に合わせて、アクションを呼ぶ（[「`action`: アクションとプロビジョナー」](../actions/README.md)） |
| `precondition`、`postcondition` | 前提と結果を確かめる（[「`precondition` / `postcondition` / `check`: 前提と結果を確かめる」](conditions.md)） |

## `create_before_destroy`: 新しいものを先に作る

リソースの作り直しは既定では古いものを削除してから、新しいものを作る。古いものを使っている間に、作り直しが入ると、その間は使えなくなる。`create_before_destroy = true` を付けると、順番が逆になり、新しいものを作ってから、古いものを削除する。

作り直しの順番を、`terraform_data` の `triggers_replace` で確かめる。まず既定の順番である。

```console
$ mkdir order
$ cd order
```

```hcl
resource "terraform_data" "app" {
  triggers_replace = "v1"
}
```

この設定を反映してから、`triggers_replace` を `"v2"` に書き換えて、もう一度反映する。

```console
$ terraform apply -auto-approve | grep -E 'Creating|Destroying|complete'
terraform_data.app: Destroying... [id=5a8f9d8c-62c2-c2be-ccd3-21675f6c5d9d]
terraform_data.app: Destruction complete after 0s
terraform_data.app: Creating...
terraform_data.app: Creation complete after 0s [id=e478bbb8-c5e0-0bd3-2cfb-b19c3612361c]
Apply complete! Resources: 1 added, 0 changed, 1 destroyed.
```

古いものの `Destroying...` が先に出て、新しいものの `Creating...` があとに続く。次に、`create_before_destroy` を付けて、もう一度作り直す。

```hcl
resource "terraform_data" "app" {
  triggers_replace = "v2"

  lifecycle {
    create_before_destroy = true
  }
}
```

この設定を反映してから、`triggers_replace` を `"v3"` に書き換えて、もう一度反映する。

```console
$ terraform apply -auto-approve | grep -E 'Creating|Destroying|complete'
terraform_data.app: Creating...
terraform_data.app: Creation complete after 0s [id=e7d9daf0-cee2-5b18-ae30-80bd269e889c]
terraform_data.app (deposed object f399d6ef): Destroying... [id=e478bbb8-c5e0-0bd3-2cfb-b19c3612361c]
terraform_data.app: Destruction complete after 0s
Apply complete! Resources: 1 added, 0 changed, 1 destroyed.
```

新しいものが先に作られ、そのあとで、古いものが削除されている。古いものは `deposed object`（退かされたオブジェクト）という名前で、削除の対象として一時的に状態に残る。計画の記号は `+/-` になる。

`create_before_destroy` は、古いものと新しいものが同時に存在できるときにしか使えない。同じファイル名のファイルを作る `local_file` に付けると、どうなるか見てみる。

```console
$ cd ..
$ mkdir same-name
$ cd same-name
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

resource "local_file" "f" {
  filename = "${path.module}/f.txt"
  content  = "v1\n"

  lifecycle {
    create_before_destroy = true
  }
}
```

この設定を反映してから、`content` を `"v2\n"` に書き換えて、もう一度反映する。

```console
$ ls
f.txt  main.tf  terraform.tfstate
$ terraform apply -auto-approve | grep -E 'Creating|Destroying|complete'
local_file.f: Creating...
local_file.f: Creation complete after 0s [id=870efcb9bdd84669a49ddd7a0b434a83bd44a935]
local_file.f (deposed object 12573e67): Destroying... [id=e1d35a6f7182bfbac1c45f6bfdc12419e06e8d59]
local_file.f: Destruction complete after 0s
Apply complete! Resources: 1 added, 0 changed, 1 destroyed.
$ ls
main.tf  terraform.tfstate  terraform.tfstate.backup
```

`apply` は成功しているのに、`f.txt` が消えた。新しいファイルを作ったあとで、古いオブジェクトの削除が同じパスのファイルを消したからである。名前が同じものを作るリソースに、`create_before_destroy` は使えない。

`create_before_destroy` は、依存先にも伝わる。`create_before_destroy` を付けたリソースが依存しているリソースは、自分には付けていなくても、作り直すときに新しいものを先に作る。

## `prevent_destroy`: 削除を止める

`prevent_destroy = true` を付けたリソースを削除する計画は、エラーになる。作り直す計画も、古いものの削除を含むので、止まる。消してはいけないデータを誤って削除しないための設定である。

```console
$ cd ..
$ mkdir prevent
$ cd prevent
```

```hcl
resource "terraform_data" "db" {
  input = "important"

  lifecycle {
    prevent_destroy = true
  }
}
```

```console
$ terraform destroy -auto-approve
terraform_data.db: Refreshing state... [id=bdc5c3e1-a8e3-5311-21c0-82f61d645583]

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  - destroy

Terraform planned the following actions, but then encountered a problem:

  # terraform_data.db will be destroyed
  - resource "terraform_data" "db" {
      - id     = "bdc5c3e1-a8e3-5311-21c0-82f61d645583" -> null
      - input  = "important" -> null
      - output = "important" -> null
    }

Plan: 0 to add, 0 to change, 1 to destroy.
╷
│ Error: Instance cannot be destroyed
│
│   on main.tf line 1:
│    1: resource "terraform_data" "db" {
│
│ Resource terraform_data.db has lifecycle.prevent_destroy set, but the plan
│ calls for this resource to be destroyed. To avoid this error and continue
│ with the plan, either disable lifecycle.prevent_destroy or reduce the scope
│ of the plan using the -target option.
╵
```

エラーは削除を止めたことと、止めたリソースのアドレスを示している。ただし、守れるのは、この設定を使って実行した計画だけである。`resource` ブロックごと設定から消すと、`lifecycle` の設定も一緒に消えるので、削除の計画は止まらない。

## `ignore_changes`: 差を無視する

設定と実物の差が、あっても構わないことがある。たとえば、別のシステムが書き換える値である。`ignore_changes` に引数の名前を並べると、その引数の差を、計画に出さない。

```console
$ cd ..
$ mkdir ignore
$ cd ignore
```

```hcl
resource "terraform_data" "config" {
  input = "v1"

  lifecycle {
    ignore_changes = [input]
  }
}
```

この設定を反映してから、`input` を `"v2"` に書き換えて、`terraform plan` を実行する。

```console
$ terraform plan
terraform_data.config: Refreshing state... [id=908a7d1e-38ce-15f1-037c-619f91f77ffb]

No changes. Your infrastructure matches the configuration.

Terraform has compared your real infrastructure against your configuration and
found no differences, so no changes are needed.
```

`input` が `"v1"` から `"v2"` に変わっているのに、計画は何も変えない。`ignore_changes = all` と書くと、すべての引数の差を無視する。作成するときの値は使われ、そのあとの差は無視される。

## `replace_triggered_by`: 別のリソースの変更で作り直す

`replace_triggered_by` に、リソースか、リソースの属性を並べる。リソースを並べると、そのリソースが更新されたとき、または作り直されたときに、このリソースを作り直す。属性を並べると、その属性の値が変わったときだけ、作り直す。参照先が作り直されても、その属性の値が同じなら、作り直さない。参照では結び付かない、二つのリソースを連動させるときに使う。

```console
$ cd ..
$ mkdir trigger
$ cd trigger
```

```hcl
resource "terraform_data" "release" {
  input = "v1"
}

resource "terraform_data" "app" {
  input = "app"

  lifecycle {
    replace_triggered_by = [terraform_data.release]
  }
}
```

この設定を反映してから、`release` の `input` を変える。

```console
$ terraform plan -no-color | grep -E '^  # |^Plan:'
  # terraform_data.app will be replaced due to changes in replace_triggered_by
  # terraform_data.release will be updated in-place
Plan: 1 to add, 1 to change, 1 to destroy.
```

`release` は、その場で更新される。`app` は、`app` の設定を何も変えていないのに、`release` の変更をきっかけにして、作り直される。

## `destroy`: 削除せずに管理をやめる

`destroy = false` を付けたリソースは、削除の計画が出ても、実物を削除せず、状態からだけ外す。

```console
$ cd ..
$ mkdir keep
$ cd keep
```

```hcl
resource "terraform_data" "a" {
  input = "x"

  lifecycle {
    destroy = false
  }
}
```

```console
$ terraform destroy -auto-approve -no-color | grep -E 'Warning|^ - |Destroy complete'
Warning: Some objects will no longer be managed by Terraform
 - terraform_data.a
Destroy complete! Resources: 0 destroyed.
$ terraform state list
```

`terraform destroy` は、`Resources: 0 destroyed` と報告する。警告は状態の記録を捨てるだけで、実物は削除しないことを知らせている。実物が残るので、もう一度管理したくなったときは、`import` で取り込み直す（[「`import`: 既存のものを取り込む」](../refactor/import.md)）。
