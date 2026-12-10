# `-out`: 計画を保存して反映する

計画を立てる実行と、反映する実行を、分けたいことがある。たとえば、CI で計画をレビューして、承認された内容だけを反映する場合である。`terraform apply` を別の実行でそのまま行うと、計画が立て直される。そのあいだに、設定や実物が変わっていれば、レビューした計画と、反映される内容が、食い違うことがある。計画をファイルに保存して、そのファイルを反映すると、レビューした内容が、そのまま反映される。

![plan -out が計画をファイルに保存し、apply がそのファイルを読んで反映する。二つの実行の間で、計画の内容は変わらない](../images/plan-file.svg)

## 保存して反映する

`terraform plan -out=ファイル名` で、計画を保存する。

```console
$ mkdir planfile-demo
$ cd planfile-demo
```

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
  }
}

variable "token" {
  type      = string
  sensitive = true
}

resource "random_pet" "a" {}

resource "terraform_data" "b" {
  input = var.token
}

output "pet" {
  value = random_pet.a.id
}
```

`token` は、機密の変数にした。値は環境変数で渡す。

```console
$ export TF_VAR_token=hunter2
$ terraform plan -out=tfplan -no-color | tail -5

Saved the plan to: tfplan

To perform exactly these actions, run the following command to apply:
    terraform apply "tfplan"
```

計画の最後に、保存したことと、反映するコマンドが出る。保存した計画の反映は `terraform apply ファイル名` である。

```console
$ terraform apply tfplan -no-color
terraform_data.b: Creating...
terraform_data.b: Creation complete after 0s [id=659b9d87-ad57-975e-6512-23197c5d39f7]
random_pet.a: Creating...
random_pet.a: Creation complete after 0s [id=hot-hamster]

Apply complete! Resources: 2 added, 0 changed, 0 destroyed.

Outputs:

pet = "hot-hamster"
```

確認の質問が出なかった。保存した計画はすでに内容を確かめたものとして、そのまま反映される。`-auto-approve` は、要らない。

## 計画ファイルの中身を読む

計画ファイルは、人が読む形式ではない。内容は `terraform show` で読む。反映が済んだ状態では差がなくなるので、先に `terraform destroy -auto-approve` で作ったものを消してから、もう一度計画を保存する。

```console
$ terraform plan -out=tfplan -no-color > /dev/null
$ terraform show -no-color tfplan | head -12

Terraform used the selected providers to generate the following execution
plan. Resource actions are indicated with the following symbols:
  + create

Terraform will perform the following actions:

  # random_pet.a will be created
  + resource "random_pet" "a" {
      + id        = (known after apply)
      + length    = 2
      + separator = "-"
```

機械が読む形で出すときは、`-json` を付ける（[「`-json`: 機械が読む形で出す」](json.md)）。

```console
$ terraform show -json tfplan | jq -c '.resource_changes[] | {address, actions: .change.actions}'
{"address":"random_pet.a","actions":["create"]}
{"address":"terraform_data.b","actions":["create"]}
```

## 計画ファイルは機密を含む

計画ファイルの実体は zip である。

```console
$ unzip -l tfplan
Archive:  tfplan
  Length      Date    Time    Name
---------  ---------- -----   ----
      453  2026-12-09 21:58   tfplan
      181  2026-12-09 21:58   tfstate
      145  2026-12-09 21:58   tfstate-prev
      313  2026-12-09 21:58   tfconfig/m-/main.tf
       41  2026-12-09 21:58   tfconfig/modules.json
     1258  2026-12-09 21:58   .terraform.lock.hcl
---------                     -------
     2391                     6 files
```

`tfplan` が、計画の本体である。計画が前提にした状態（`tfstate`）と、設定のコピー（`tfconfig/`）、ロックファイルも一緒に入っている。

機密の変数 `token` に渡した値 `hunter2` は計画ファイルの中に、そのまま入っている。

```console
$ mkdir unpacked
$ unzip -q tfplan -d unpacked
$ grep -rl hunter2 unpacked
unpacked/tfplan
```

`terraform show -json` も、変数の値を、そのまま出す。

```console
$ terraform show -json tfplan | jq -c '.variables'
{"token":{"value":"hunter2"}}
```

`sensitive = true` が隠すのは、`plan` と `apply` の画面の表示である。計画ファイルや、`show -json` の出力には、値が含まれる。CI の成果物として保存するときは、保存先の権限を、状態ファイルと同じように扱う。

## 古くなった計画は反映できない

計画を保存したあとに、状態が変わると、その計画は反映できなくなる。計画が前提にした状態と、いまの状態が、食い違うためである。

```console
$ terraform plan -out=stale.tfplan -no-color > /dev/null
$ terraform apply -auto-approve -no-color > /dev/null
```

`stale.tfplan` を保存したあとに、別の `apply` で状態を変えた。この計画を反映する。

```console
$ terraform apply stale.tfplan -no-color

Error: Saved plan is stale

The given plan file can no longer be applied because the state was changed by
another operation after the plan was created.
```

`Saved plan is stale` のエラーで止まる。計画を作り直して、確認し直す。

## 削除の計画も保存できる

`-destroy` と `-out` は組み合わせられる。

```console
$ terraform plan -destroy -out=destroy.tfplan -no-color | tail -4
Saved the plan to: destroy.tfplan

To perform exactly these actions, run the following command to apply:
    terraform apply "destroy.tfplan"
$ terraform apply destroy.tfplan -no-color | tail -3
random_pet.a: Destruction complete after 0s

Apply complete! Resources: 0 added, 0 changed, 2 destroyed.
```
