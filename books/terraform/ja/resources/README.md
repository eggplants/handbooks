# リソースとデータソース

Terraform の設定の中心はリソースとデータソースの二つである。リソースは、Terraform が作成し、変更し、削除する対象を宣言する。データソースはすでにあるものの情報を、読み取り専用で取り込む。

| | リソース（`resource`） | データソース（`data`） |
|---|---|---|
| 目的 | 管理するものを宣言する | すでにあるものの情報を読む |
| 状態への記録 | 記録する | 記録する（読んだ値のスナップショット） |
| `apply` | 作り、変え、消す | 読むだけ。何も変えない |
| 計画の記号 | `+` `~` `-` `-/+` `+/-` | `<=`（読み取りを `apply` まで延ばすときだけ） |
| 参照 | `local_file.greeting` | `data.local_file.motd` |

どちらも、種類（`local_file`、`random_pet`）はプロバイダーが決める。名前は設定の中で参照するために、書く人が付ける。

## リソースの一生

プロバイダーはリソースの種類ごとに、作成、読み取り、更新、削除の四つの操作を実装している。`terraform apply` は、計画に応じて、その操作を呼び出す。

設定にあって状態にないリソースは作成する。設定にも状態にもあるリソースは読み取って、設定との差があれば更新する。更新できない属性が変わったときは、削除して作成し直す。設定になくて状態にあるリソースは削除する。

## プロバイダーのリソースを調べる

リソースやデータソースが、どんな引数と属性を持つかは、プロバイダーのドキュメント（Terraform Registry の各プロバイダーのページ）に書かれている。取得済みのプロバイダーなら、手元で調べることもできる。`terraform providers schema -json` が、プロバイダーの定義をすべて JSON で出力する。`jq` で絞ると、`random_pet` の属性が分かる。

```console
$ mkdir schema
$ cd schema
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
```

```console
$ terraform providers schema -json | jq -r '.provider_schemas["registry.terraform.io/hashicorp/random"].resource_schemas.random_pet.block.attributes | to_entries[] | "\(.key): \(.value.type), \(if .value.required then "required" elif .value.optional then "optional" else "computed" end)"'
id: string, computed
keepers: ["map","string"], optional
length: number, optional
prefix: string, optional
separator: string, optional
```

引数として書けるのは `required`（必須）と `optional`（任意）の属性で、`computed` の属性は、作成後にプロバイダーが決める値である。`random_pet` では、`keepers`、`length`、`prefix`、`separator` が引数で、`id` は作成後に決まる。`terraform_data` のように、プロバイダーを取得しなくても使える組み込みのリソースもある。
