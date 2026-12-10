# 状態ファイルの中身と `terraform state`

## 状態ファイルを読む

状態ファイルは JSON である。`random_pet` を一つ作る設定を反映して、中身を読む。

```console
$ mkdir file-demo
$ cd file-demo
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

resource "random_pet" "name" {
  length = 2
}

output "pet" {
  value = random_pet.name.id
}
```

最上位のキーを見る。

```console
$ jq 'del(.resources)' terraform.tfstate
{
  "version": 4,
  "terraform_version": "1.17.3",
  "serial": 2,
  "lineage": "d77d6165-69da-5241-7a8d-1e8ebf2150df",
  "outputs": {
    "pet": {
      "value": "ample-hookworm",
      "type": "string"
    }
  },
  "check_results": null
}
```

| キー | 意味 |
|---|---|
| `version` | 状態ファイルの形式のバージョン |
| `terraform_version` | 最後に書き込んだ Terraform のバージョン |
| `serial` | 更新のたびに増える通し番号 |
| `lineage` | この状態の系統を表す ID。状態を作ったときに決まり、変わらない |
| `outputs` | 出力値 |
| `resources` | リソースのリスト |
| `check_results` | `check` ブロックの検査の結果（`check` ブロックがなければ `null`） |

`serial` と `lineage` は誤った状態で上書きしてしまうことを防ぐために使われる。`lineage` が違う状態を、いまの状態の上に書き込もうとすると、Terraform は止まる。

`resources` の中身はリソースごとに、種類、名前、プロバイダー、インスタンスの属性を持っている。

```console
$ jq '.resources[0] | {mode, type, name, provider, attributes: .instances[0].attributes}' terraform.tfstate
{
  "mode": "managed",
  "type": "random_pet",
  "name": "name",
  "provider": "provider[\"registry.terraform.io/hashicorp/random\"]",
  "attributes": {
    "id": "ample-hookworm",
    "keepers": null,
    "length": 2,
    "prefix": null,
    "separator": "-"
  }
}
```

状態ファイルを、スクリプトで直接読むのは、避ける。形式は Terraform のバージョンで変わりうる。値が欲しいだけなら、`terraform output -json` や、`terraform show -json` を使う（[「`-json`: 機械が読む形で出す」](../run/json.md)）。

## `terraform state` のコマンド

状態を、安全に調べたり変更したりするために、`terraform state` のサブコマンドがある。

| コマンド | 働き |
|---|---|
| `state identities` | リソースのアイデンティティの一覧（`-json` が必須） |
| `state list` | 状態にあるリソースのアドレスを、一覧にする |
| `state show ADDR` | 一つのリソースの属性を表示する |
| `state mv SRC DEST` | リソースのアドレスを変える |
| `state rm ADDR` | リソースを、状態から外す（実物は消さない） |
| `state pull` | 状態を、標準出力に書き出す |
| `state push FILE` | 状態ファイルで、状態を置き換える |
| `state replace-provider` | 状態の中のプロバイダーのソースを書き換える |

```console
$ terraform state list
random_pet.name
$ terraform state show random_pet.name
# random_pet.name:
resource "random_pet" "name" {
    id        = "ample-hookworm"
    length    = 2
    separator = "-"
}
$ terraform state show -json random_pet.name | jq -c '.resource | {type, name, values}'
{"type":"random_pet","name":"name","values":{"id":"ample-hookworm","keepers":null,"length":2,"prefix":null,"separator":"-"}}
```

`terraform state show -json` は、一つのリソースの属性を、JSON で表示する。

### `state mv`: アドレスを変える

リソースの名前を、設定で変えると、Terraform は、古いリソースを削除して、新しいリソースを作ろうとする。実物を作り直さずに、名前だけを変えたいときは、`state mv` で、状態のアドレスを変えておく。

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
  }
}

resource "random_pet" "renamed" {
  length = 2
}

output "pet" {
  value = random_pet.renamed.id
}
```

設定の名前だけを `renamed` に変えたとき、状態のアドレスは `name` のままである。

```console
$ terraform plan -no-color | grep -E '^  # |^Plan:'
  # random_pet.name will be destroyed
  # (because random_pet.name is not in configuration)
  # random_pet.renamed will be created
Plan: 1 to add, 0 to change, 1 to destroy.
```

古い `name` を削除して、新しい `renamed` を作る計画になった。状態のアドレスを移す。

```console
$ terraform state mv random_pet.name random_pet.renamed
Move "random_pet.name" to "random_pet.renamed"
Successfully moved 1 object(s).
$ terraform plan -no-color | grep -E 'No changes|^Plan:'
No changes. Your infrastructure matches the configuration.
$ ls
main.tf  terraform.tfstate  terraform.tfstate.1796852007.backup
```

差が無くなった。`state mv` は、状態を直接書き換える操作なので、実行する前に、バックアップが作られる。名前の変更を、設定ファイルに残して、チームで共有したいときは、`moved` ブロックを使う（[「`moved`: 名前を変える」](../refactor/moved.md)）。

### `state rm`: 状態から外す

`state rm` は、リソースを、状態から外す。実物は消えずに残る。Terraform はそのリソースのことを忘れる。

```console
$ terraform state rm random_pet.renamed
Removed random_pet.renamed
Successfully removed 1 resource instance(s).
$ terraform state list
```

状態から外れたリソースは、設定に残っていれば、次の `plan` で、新しく作る計画になる。管理をやめたいだけなら、設定からも消す。設定の中に、管理をやめる意図を残すには、`removed` ブロックを使う（[「`removed`: 管理をやめる」](../refactor/removed.md)）。

### `state pull`

`terraform state pull` は、状態を、標準出力に書き出す。バックエンドがリモートでも、同じように読み出せる。バックアップや、調査に使う。

```console
$ terraform state pull | jq '{serial, lineage, resources: (.resources | length)}'
{
  "serial": 4,
  "lineage": "d77d6165-69da-5241-7a8d-1e8ebf2150df",
  "resources": 0
}
```

`state push` は、状態を置き換える。誤った状態で上書きすると、リソースの記録が失われる。使うのは、障害の復旧など、手順が決まっているときだけにする。`lineage` が違う状態や、`serial` が小さい状態は、既定では拒まれる。`-force` を付けると、その確認を飛ばして上書きしてしまう。

## バックアップ

ローカルの状態では、状態を書き換えるコマンドが、書き換える前の状態を、バックアップとして残す。`terraform apply` は、`terraform.tfstate.backup`（1 世代前のコピー）を残す。`state mv`、`state rm`、`state replace-provider` は `terraform.tfstate.<UNIX 時刻>.backup` という名前のファイルを作る。バックアップの置き場所は `-backup` で変えられる。リモートのバックエンドの状態はバックエンドの機能（S3 のバージョニングなど）で、世代を残す。
