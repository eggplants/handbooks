# `workspace`: 同じ設定で状態を分ける

一つのバックエンドに、同じ設定から作った、複数の状態を持たせる仕組みが、**ワークスペース**である。ワークスペースには名前があり、名前ごとに、別の状態を持つ。最初から、`default` というワークスペースがあり、ここまでの例はすべて `default` を使っていた。

## ワークスペースを作る

設定の中では `terraform.workspace` で、いま選んでいるワークスペースの名前が読める。この名前を、リソースの属性に入れて、ワークスペースごとの違いを作る。

```console
$ mkdir workspace-demo
$ cd workspace-demo
```

```hcl
resource "terraform_data" "app" {
  input = "app-${terraform.workspace}"
}

output "name" {
  value = terraform_data.app.output
}
```

この設定は、`default` ワークスペースに、`terraform init` と `terraform apply` で反映してある。いまのワークスペースと、出力値を確かめる。

```console
$ terraform workspace show
default
$ terraform output name
"app-default"
```

新しいワークスペースを作ると、そのまま、作ったワークスペースに切り替わる。新しいワークスペースの状態は、ふつうは空である（`-state=ファイル` を付けると、既存の状態ファイルの状態を、新しいワークスペースにコピーできる）。

```console
$ terraform workspace new staging
Created and switched to workspace "staging"!

You're now on a new, empty workspace. Workspaces isolate their state,
so if you run "terraform plan" Terraform will not see any existing state
for this configuration.
$ terraform plan -no-color | grep -E '^Plan:'
Plan: 1 to add, 0 to change, 0 to destroy.
```

`default` に作ったリソースは、`staging` には無いので、`plan` は、新しく作る計画を示す。`apply` すると、`staging` の状態に、リソースができる。

```console
$ terraform apply -auto-approve -no-color | grep -E 'Apply complete'
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
$ terraform output name
"app-staging"
```

ワークスペースの一覧と、切り替えは、次のコマンドである。選んでいるワークスペースには、`*` が付く。

```console
$ terraform workspace list
  default
* staging
$ terraform workspace select default
Switched to workspace "default".
$ terraform output name
"app-default"
```

`default` に戻ると、`default` の状態が使われ、出力値が `app-default` に戻った。機械が読む形で一覧を得るには、`-json` を付ける。

```console
$ terraform workspace list -json
{
  "format_version": "1.0",
  "workspaces": [
    {
      "name": "default",
      "is_current": true
    },
    {
      "name": "staging"
    }
  ],
  "diagnostics": []
}
```

## 状態はどこに置かれるか

ワークスペースごとの状態の置き場所は、バックエンドが決める。`local` バックエンドでは、`default` は、`terraform.tfstate` で、ほかのワークスペースは、`terraform.tfstate.d/<名前>/terraform.tfstate` である。

```console
$ find . -name 'terraform.tfstate' | sort
./terraform.tfstate
./terraform.tfstate.d/staging/terraform.tfstate
```

`pg` や `s3` などのバックエンドではバックエンドの中に、ワークスペースの名前ごとに、状態が入る（[「`backend`: 状態の置き場所を変える」](backend.md)で見た `states` テーブルの `name` 列がそれである）。

## 削除する

ワークスペースを削除するには、別のワークスペースに切り替えてから、`workspace delete` を実行する。状態にリソースが残っているワークスペースは、既定では削除できない。リソースが残ったまま状態を消すと、実物が、管理されないまま残るからである。`-force` を付けると削除できるが、実物は残る。`default` と、選んでいるワークスペースは、`-force` を付けても削除できない。

```console
$ terraform workspace delete staging
╷
│ Error: Workspace is not empty
│
│ Workspace "staging" is currently tracking the following resource instances:
│   - terraform_data.app
│
│ Deleting this workspace would cause Terraform to lose track of any associated
│ remote objects, which would then require you to delete them manually outside
│ of Terraform. You should destroy these objects with Terraform before deleting
│ the workspace.
│
│ If you want to delete this workspace anyway, and have Terraform forget about
│ these managed objects, use the -force option to disable this safety check.
╵
```

先に、`terraform destroy` で、そのワークスペースのリソースを削除してから、ワークスペースを削除する。

```console
$ terraform workspace select staging
Switched to workspace "staging".
$ terraform destroy -auto-approve -no-color | grep -E 'Destroy complete'
Destroy complete! Resources: 1 destroyed.
$ terraform workspace select default
Switched to workspace "default".
$ terraform workspace delete staging
Deleted workspace "staging"!
```

## ワークスペースの使いどころ

ワークスペースは、状態を分けるだけで、設定や、バックエンドの認証情報、アクセス制御は、共通である。すべてのワークスペースが同じバックエンドの、同じ権限で動く。

そのため、本番と開発のように、**分離したい環境**を、ワークスペースだけで分けるのは、向いていない。開発の設定を実行している人が、同じ権限で、本番のワークスペースを選んで、実行できてしまう。環境ごとに、作業ディレクトリ、バックエンド、認証情報を分けるほうが、安全に分けられる（[「環境ごとに値を切り替える」](../recipes/environments.md)）。

ワークスペースが向いているのは、同じ構成の、短命なコピーを作るときである。ブランチごとの検証環境を、一時的に立てて、使い終えたら削除する、といった使い方である。
