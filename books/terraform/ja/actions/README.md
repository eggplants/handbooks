# `action`: アクションとプロビジョナー

Terraform が管理するのは、リソースの状態である。作る、変える、消すといった操作の結果が、状態に残る。一方で、「コマンドを 1 回実行する」「通知を送る」「キャッシュを無効にする」のように、実行しただけで、結果を状態に持たない操作もある。こうした操作を、設定に書く仕組みが二つある。**アクション**と**プロビジョナー**である。

![アクションは、リソースの作成や更新の前後で呼び出されるか、コマンドから単独で呼び出される。プロビジョナーは、リソースの作成時か削除時に、そのリソースの中から実行される](../images/action.svg)

## アクション

アクションは、プロバイダーが定義する操作である。`action` ブロックに、種類と名前を付けて、設定を書く。`hashicorp/local` プロバイダーはコマンドを実行する `local_command` というアクションを持つ。

どのプロバイダーがどんなアクションを持つかは、`terraform providers schema -json` で分かる。

```console
$ mkdir actions-demo
$ cd actions-demo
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

action "local_command" "hello" {
  config {
    command   = "echo"
    arguments = ["hello from an action"]
  }
}

resource "terraform_data" "app" {
  input = "v1"

  lifecycle {
    action_trigger {
      events  = [after_create, after_update]
      actions = [action.local_command.hello]
    }
  }
}
```

```console
$ terraform providers schema -json | jq -c '.provider_schemas | to_entries[] | {provider: .key, actions: (.value.action_schemas // {} | keys)}'
{"provider":"registry.terraform.io/hashicorp/local","actions":["local_command"]}
{"provider":"terraform.io/builtin/terraform","actions":[]}
$ terraform providers schema -json | jq -c '.provider_schemas["registry.terraform.io/hashicorp/local"].action_schemas.local_command.block.attributes | keys'
["arguments","command","environment","stdin","working_directory"]
```

`local_command` の引数は `command`、`arguments`、`environment`、`stdin`、`working_directory` である。

### リソースの変更に合わせて呼ぶ

アクションを、リソースの変更に結び付けるのが、`lifecycle` ブロックの中の `action_trigger` である。

| 引数 | 意味 |
|---|---|
| `events` | アクションを呼ぶ時点。`before_create`、`after_create`、`before_update`、`after_update`、`before_destroy`、`after_destroy` から選ぶ |
| `actions` | 呼ぶアクション。`action.種類.名前` の形で書く |
| `condition` | 真のときだけ呼ぶ |
| `on_failure` | アクションが失敗したときの扱い |

上の設定は `terraform_data.app` の作成と更新のあとに、`hello` を呼ぶ。計画にはリソースの変更に続けて、呼ばれるアクションが載る。

```console
$ terraform plan -no-color | sed -n '/Terraform will perform/,/^Plan:/p'
Terraform will perform the following actions:

  # terraform_data.app will be created
  + resource "terraform_data" "app" {
      + id     = (known after apply)
      + input  = "v1"
      + output = (known after apply)
    }

    # Actions to be invoked after this change in order:
    # action.local_command.hello
    action "local_command" "hello" {
        config {
            arguments = [
                "hello from an action",
            ]
            command   = "echo"
        }
    }


Plan: 1 to add, 0 to change, 0 to destroy. Actions: 1 to invoke.
```

`Plan:` の行の末尾に、`Actions: 1 to invoke.` が付いている。反映すると、アクションが、リソースの作成のあとに呼ばれる。

```console
$ terraform apply -auto-approve -no-color | sed -n '/^Action started/,/^Apply complete/p'
Action started: action.local_command.hello (triggered by terraform_data.app)
Action action.local_command.hello (triggered by terraform_data.app):

hello from an action


Action complete: action.local_command.hello (triggered by terraform_data.app)
terraform_data.app: Creation complete after 0s [id=23a1cf45-2185-f0f5-bc25-4c7bea685228]

Apply complete! Resources: 1 added, 0 changed, 0 destroyed. Actions: 1 invoked.
```

`triggered by terraform_data.app` が、呼んだ側である。リソースに変更がないときは、アクションは呼ばれない。

```console
$ terraform apply -auto-approve -no-color | grep -E 'Action|Apply complete|No changes'
No changes. Your infrastructure matches the configuration.
Apply complete! Resources: 0 added, 0 changed, 0 destroyed.
```

`terraform_data.app` の `input` を変えると、`after_update` で、もう一度呼ばれる。

```console
$ sed -i 's/"v1"/"v2"/' main.tf
$ terraform apply -auto-approve -no-color | sed -n '/^Action started/,/^Apply complete/p'
Action started: action.local_command.hello (triggered by terraform_data.app)
Action action.local_command.hello (triggered by terraform_data.app):

hello from an action


Action complete: action.local_command.hello (triggered by terraform_data.app)
terraform_data.app: Modifications complete after 0s [id=23a1cf45-2185-f0f5-bc25-4c7bea685228]

Apply complete! Resources: 0 added, 1 changed, 0 destroyed. Actions: 1 invoked.
```

### コマンドから単独で呼ぶ

リソースの変更がなくても、アクションだけを呼びたいときは、`terraform apply -invoke=action.種類.名前` を使う。

```console
$ terraform apply -invoke=action.local_command.hello -auto-approve -no-color | sed -n '/^Action started/,/^Apply complete/p'
Action started: action.local_command.hello (triggered by CLI)
Action action.local_command.hello (triggered by CLI):

hello from an action


Action complete: action.local_command.hello (triggered by CLI)

Apply complete! Resources: 0 added, 0 changed, 0 destroyed. Actions: 1 invoked.
```

`triggered by CLI` と出る。`-invoke` は、`terraform apply -help` には載っていないが、使える。1 回に指定できるアクションは、一つだけである。

```console
$ terraform apply -invoke=action.local_command.hello -invoke=action.local_command.hello -auto-approve -no-color 2>&1 | grep -A2 '^Error'
Error: Invalid arguments

Only one action can be invoked at a time.
```

### 条件を付ける

`condition` が `false` なら、アクションは呼ばれない。変数 `notify` で、呼ぶかどうかを切り替える。`condition` は、`before_destroy` や `after_destroy` を含む `action_trigger` には書けない（`Condition on destroy action` というエラーになる）。

```console
$ cd ..
$ mkdir actions-condition
$ cd actions-condition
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

variable "notify" {
  type    = bool
  default = false
}

action "local_command" "hello" {
  config {
    command   = "echo"
    arguments = ["hello"]
  }
}

resource "terraform_data" "app" {
  input = "v1"

  lifecycle {
    action_trigger {
      events    = [after_create]
      condition = var.notify
      actions   = [action.local_command.hello]
    }
  }
}
```

```console
$ terraform apply -auto-approve -no-color | grep -E 'Action|Apply complete'
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
```

`notify` が `false`（既定）なので、アクションは呼ばれなかった。リソースを作り直して、`notify` を `true` にする。

```console
$ terraform apply -auto-approve -replace=terraform_data.app -var notify=true -no-color | sed -n '/^Action started/,/^Apply complete/p'
Action started: action.local_command.hello (triggered by terraform_data.app)
Action action.local_command.hello (triggered by terraform_data.app):

hello


Action complete: action.local_command.hello (triggered by terraform_data.app)
terraform_data.app: Creation complete after 0s [id=bfc6d9cf-aeb8-f9bb-8f7c-27a6a7359106]

Apply complete! Resources: 1 added, 0 changed, 1 destroyed. Actions: 1 invoked.
```

今度は作成のあとに、アクションが呼ばれた。

`condition` に変数を使うときには、注意がある。確かめた 1.17.3 では、`condition` が、入力変数（`var.`）やローカル値（`local.`）を参照していると、`terraform destroy` が、エラーで失敗した。

```console
$ terraform destroy -auto-approve -no-color 2>&1 | grep -E '^Error|^Destroy complete'
Error: Reference to uninitialized variable
```

`condition` を、定数や、`terraform.workspace` を使った式に書き換えると、削除できた。変数に応じてアクションを切り替える設定で、`terraform destroy` を使うときは、削除の前に、`condition` を書き換える必要がある。

### アクションが失敗したとき

アクションが失敗したときの扱いは、`on_failure` で決める。常に失敗する `false` コマンドで、三つの値の違いを見る。

```console
$ cd ..
$ mkdir actions-failure
$ cd actions-failure
```

`on_failure` を書かないと、`halt` になる。

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.9"
    }
  }
}

action "local_command" "broken" {
  config {
    command = "false"
  }
}

resource "terraform_data" "app" {
  input = "v1"

  lifecycle {
    action_trigger {
      events  = [after_create]
      actions = [action.local_command.broken]
    }
  }
}
```

```console
$ terraform apply -auto-approve -no-color > /dev/null 2>&1; echo $?
1
$ terraform state list
terraform_data.app
$ terraform plan -no-color | grep -E 'No changes|Plan:'
No changes. Your infrastructure matches the configuration.
```

`halt` では、反映が失敗として終わる（終了コード 1）。しかし、リソースは状態に残った。次の計画に、変更はない。失敗したアクションは自動ではやり直されない。

`on_failure = continue` は、失敗を警告に変えて、反映を続ける。前の例で作ったリソースを `terraform destroy` で消してから、設定を次のように書き換えて、新しく作る。

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.9"
    }
  }
}

action "local_command" "broken" {
  config {
    command = "false"
  }
}

resource "terraform_data" "app" {
  input = "v1"

  lifecycle {
    action_trigger {
      events     = [after_create]
      actions    = [action.local_command.broken]
      on_failure = continue
    }
  }
}
```

```console
$ terraform apply -auto-approve -no-color > apply.log 2>&1; echo $?
0
$ grep -E '^Warning|Apply complete' apply.log
Warning: Command Execution Failed
Apply complete! Resources: 1 added, 0 changed, 0 destroyed. Actions: 1 invoked, 1 failed.
```

終了コードは 0 で、警告が出て、`Actions: 1 invoked, 1 failed.` と数えられる。

`on_failure = taint` は、作成したばかりのリソースに、「壊れている」という印を付ける。次の計画で、リソースが作り直しの対象になり、アクションも、もう一度呼ばれる。ここでも、先に `terraform destroy` でリソースを消してから、設定を書き換えて、新しく作る。

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.9"
    }
  }
}

action "local_command" "broken" {
  config {
    command = "false"
  }
}

resource "terraform_data" "app" {
  input = "v1"

  lifecycle {
    action_trigger {
      events     = [after_create]
      actions    = [action.local_command.broken]
      on_failure = taint
    }
  }
}
```

```console
$ terraform apply -auto-approve -no-color > /dev/null 2>&1; echo $?
1
$ terraform plan -no-color | grep -E 'tainted|Plan:'
  # terraform_data.app is tainted, so must be replaced
Plan: 1 to add, 0 to change, 1 to destroy. Actions: 1 to invoke.
```

| `on_failure` | 反映 | 作ったリソース | 次の計画 |
|---|---|---|---|
| `halt`（既定） | 失敗で終わる | 状態に残る | 変更なし |
| `continue` | 警告を出して続ける | 状態に残る | 変更なし |
| `taint` | 失敗で終わる | 印が付く | 作り直す |

表は、作成のときの動きである。削除のとき（`before_destroy`、`after_destroy`）に呼ばれたアクションが失敗した場合は、`halt` でも、反映は止まらない。失敗は警告になり、`terraform destroy` は続いて、終了コード 0 で終わる。

## プロビジョナー

プロビジョナーはリソースの作成時か削除時に、そのリソースの中から、コマンドを実行する仕組みである。リソースの内側に、`provisioner` ブロックを書く。`local-exec` は、Terraform を実行しているマシンで、コマンドを動かす。

```console
$ cd ..
$ mkdir provisioner-demo
$ cd provisioner-demo
```

```hcl
resource "terraform_data" "app" {
  input = "v1"

  provisioner "local-exec" {
    command = "echo created ${self.input} > provisioned.txt"
  }

  provisioner "local-exec" {
    when    = destroy
    command = "echo destroyed ${self.input} >> provisioned.txt"
  }
}
```

`self` は、プロビジョナーを持つリソース自身である。`when = destroy` を付けたプロビジョナーは、リソースの削除時に実行される。付けないものは作成時に実行される。

```console
$ terraform apply -auto-approve -no-color | grep -E 'Provisioning|Executing|Apply complete'
terraform_data.app: Provisioning with 'local-exec'...
terraform_data.app (local-exec): Executing: ["/bin/sh" "-c" "echo created v1 > provisioned.txt"]
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
$ cat provisioned.txt
created v1
```

### プロビジョナーの結果は状態に残らない

作成時のプロビジョナーが作ったファイルを、消してみる。

```console
$ rm provisioned.txt
$ terraform plan -no-color | grep -E 'No changes|Plan:'
No changes. Your infrastructure matches the configuration.
```

Terraform は、ファイルが消えたことに気づかない。プロビジョナーが何をしたかは、状態に記録されないからである。

作成時のプロビジョナーはリソースを更新しても、実行されない。

```console
$ sed -i 's/"v1"/"v2"/' main.tf
$ terraform apply -auto-approve -no-color | grep -E 'Executing|Apply complete'
Apply complete! Resources: 0 added, 1 changed, 0 destroyed.
$ ls provisioned.txt
ls: cannot access 'provisioned.txt': No such file or directory
```

実行されるのは、作成時だけなので、`provisioned.txt` は、作り直されなかった。削除時のプロビジョナーは削除の直前に、実行される。

```console
$ terraform destroy -auto-approve -no-color | grep -E 'Executing|Destroy complete'
terraform_data.app (local-exec): Executing: ["/bin/sh" "-c" "echo destroyed v2 >> provisioned.txt"]
Destroy complete! Resources: 1 destroyed.
$ cat provisioned.txt
destroyed v2
```

削除のときの `self.input` は `v2` だった。更新後の値である。

### プロビジョナーが失敗したとき

作成時のプロビジョナーが失敗すると、リソースには、作成に失敗した印が付く。

```hcl
resource "terraform_data" "app" {
  provisioner "local-exec" {
    command = "echo boom >&2; exit 3"
  }
}
```

```console
$ terraform apply -auto-approve -no-color 2>&1 | grep -E '^Error|Error running'
Error: local-exec provisioner error
Error running command 'echo boom >&2; exit 3': exit status 3. Output: boom
$ terraform state list
terraform_data.app
$ terraform plan -no-color | grep -E 'tainted|Plan:'
  # terraform_data.app is tainted, so must be replaced
Plan: 1 to add, 0 to change, 1 to destroy.
```

リソースは状態に残るが、`tainted` の印が付いて、次の計画で、作り直しの対象になる。プロビジョナーにも `on_failure` があり、`continue` にすると、失敗を無視して続ける（既定は `fail`）。削除時のプロビジョナーが失敗したときは、`terraform destroy` が失敗で終わり、リソースは状態に残るが、印は付かない。

## どちらを使うか

| | アクション | プロビジョナー |
|---|---|---|
| 書く場所 | `action` ブロックと、リソースの `action_trigger` | リソースの中の `provisioner` ブロック |
| 呼ばれる時点 | 作成、更新、削除の前後。`-invoke` で、単独でも呼べる | 作成時と削除時 |
| 計画への表示 | `Actions: 1 to invoke` と出る | 出ない |
| 失敗したとき | `on_failure` で、`halt`、`continue`、`taint` から選べる | 作成時は、リソースに印が付く。`on_failure = continue` で、失敗を無視することもできる |

どちらの結果も状態には残らない。コマンドの結果を、Terraform が管理したいときは、そのコマンドに当たるリソースを、プロバイダーが持っていないかを、先に調べる。プロビジョナーの結果を Terraform が確かめられないことは、上で見たとおりである。
