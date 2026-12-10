# `jq` で計画を検査して CI で止める

CI で `terraform apply` まで自動で行うとき、気がかりなのは意図しない削除である。設定の書き換えが思いがけずリソースの作り直しを引き起こすことがある。`lifecycle` の `prevent_destroy` はリソースごとに削除を止めるが、`resource` ブロックごと消すと、設定の中の守りも一緒に消える（[「`lifecycle`: 作り直しと削除の振る舞いを変える」](../resources/lifecycle.md)）。設定の外に置く検査があれば、そうした変更も止められる。

その検査を、計画ファイルの JSON と `jq` で作る。流れは次のとおりである。

1. `terraform plan -out=tfplan` で、計画を保存する。
2. `terraform show -json tfplan` の出力を、`jq` で検査する。
3. 検査を通ったときだけ、`terraform apply tfplan` を実行する。

## 計画の JSON から削除を見つける

計画の JSON には、リソースごとの変更が `resource_changes` に入っている。`change.actions` が、計画される操作で、`action_reason` が、その理由である。

実演のため、四つのリソースを作る。

```console
$ mkdir guard-demo
$ cd guard-demo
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

resource "random_pet" "keep" {}

resource "random_pet" "replace_me" {
  length = 2
}

resource "random_pet" "drop_me" {}

resource "terraform_data" "update_me" {
  input = "v1"
}
```

設定を変える。`replace_me` の `length` を変えて、`drop_me` のブロックを消して、`update_me` の `input` を変える。新しいリソース `new` も足す。

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
  }
}

resource "random_pet" "keep" {}

resource "random_pet" "replace_me" {
  length = 3
}

resource "random_pet" "new" {}

resource "terraform_data" "update_me" {
  input = "v2"
}
```

```console
$ terraform plan -out=tfplan -no-color > /dev/null
$ terraform show -json tfplan | jq -c '.resource_changes[] | {address, actions: .change.actions, reason: .action_reason}'
{"address":"random_pet.drop_me","actions":["delete"],"reason":"delete_because_no_resource_config"}
{"address":"random_pet.keep","actions":["no-op"],"reason":null}
{"address":"random_pet.new","actions":["create"],"reason":null}
{"address":"random_pet.replace_me","actions":["delete","create"],"reason":"replace_because_cannot_update"}
{"address":"terraform_data.update_me","actions":["update"],"reason":null}
```

`actions` の値は次のように読む。

| `actions` | 意味 |
|---|---|
| `["no-op"]` | 何もしない |
| `["create"]` | 作る |
| `["update"]` | その場で更新する |
| `["delete"]` | 削除する |
| `["delete", "create"]` | 削除してから作る（作り直し） |
| `["create", "delete"]` | 作ってから削除する（`create_before_destroy` の作り直し） |
| `["forget"]` | 状態から外す（`removed` ブロックの `destroy = false`） |
| `["read"]` | データソースを読む（読み取りが `apply` まで延びるとき） |

`action_reason` は、そのアクションになった理由である。削除や作り直しの理由が多いが、データソースの読み取りが `apply` まで延びるときにも、`read_because_config_unknown` のような値が付く。上の出力に出てきたのは、設定から消えたための `delete_because_no_resource_config` と、値を変えられないための `replace_because_cannot_update` である。`-replace` で指定したときは `replace_by_request`、印が付いていたときは `replace_because_tainted` になる。

削除を含む変更は `actions` に `"delete"` を含むものである。作り直しも含まれる。

```console
$ terraform show -json tfplan | jq -r '.resource_changes[] | select(.change.actions | index("delete")) | .address'
random_pet.drop_me
random_pet.replace_me
```

## 検査のスクリプト

この検査を、スクリプトにする。削除を含む計画が見つかったら、一覧を出して、失敗で終わる。意図した削除のときは、環境変数 `ALLOW_DESTROY=yes` で通す。

```sh
#!/bin/sh
# 使い方: sh check-plan.sh tfplan
set -eu

plan=$1
json=$(terraform show -json "$plan")
found=$(printf '%s' "$json" | jq -r '
  (.resource_changes // [])[]
  | select(.change.actions | index("delete"))
  | "  \(.address)  (\(.action_reason // "-"))"')

if [ -n "$found" ] && [ "${ALLOW_DESTROY:-no}" != "yes" ]; then
  echo "削除を含む計画です:" >&2
  echo "$found" >&2
  exit 1
fi
```

`jq` の `// "-"` と `// []` は、値が `null` のときの代わりの値である。`resource_changes` は、リソースが一つもない計画の JSON には出ないので、`// []` で空の配列にしている。`terraform show` の結果は、パイプではなく、別の代入で受ける。パイプでつなぐと、`terraform show` が失敗しても、`sh` は、最後の `jq` の終了コードしか見ないので、壊れた計画ファイルを、検査が通してしまう。

先ほどの計画を検査する。

```console
$ sh check-plan.sh tfplan; echo "終了コード: $?"
削除を含む計画です:
  random_pet.drop_me  (delete_because_no_resource_config)
  random_pet.replace_me  (replace_because_cannot_update)
終了コード: 1
```

二つのリソースが見つかり、終了コード 1 で止まった。意図した削除なら、`ALLOW_DESTROY=yes` を付ける。

```console
$ ALLOW_DESTROY=yes sh check-plan.sh tfplan; echo "終了コード: $?"
終了コード: 0
```

## ほかの検査の例

`resource_changes` の項目を使うと、ほかの条件でも検査できる。

| 項目 | 内容 |
|---|---|
| `.address` | リソースのアドレス |
| `.type` | リソースの種類 |
| `.change.actions` | 計画される操作 |
| `.action_reason` | そのアクションになった理由（ないときもある） |

リソースの種類で絞るときは、`.type` を使う。たとえば、`random_pet` への変更が何件あるかを数える。

```console
$ terraform show -json tfplan | jq '[.resource_changes[] | select(.type == "random_pet" and (.change.actions != ["no-op"]))] | length'
3
```

終了コードで判定したいときは、`jq -e` を使う。`jq -e` は、最後の出力が `false` か `null` のとき、終了コード 1 で終わる。

```console
$ terraform show -json tfplan | jq -e '[.resource_changes[] | select(.change.actions | index("delete"))] | length == 0'; echo "終了コード: $?"
false
終了コード: 1
```

## 計画から反映までをつなぐ

`&&` でつなぐと、検査が失敗したときに、`apply` が実行されない。

```console
$ sh check-plan.sh tfplan && terraform apply -no-color tfplan; echo "終了コード: $?"
削除を含む計画です:
  random_pet.drop_me  (delete_because_no_resource_config)
  random_pet.replace_me  (replace_because_cannot_update)
終了コード: 1
```

削除を含まない計画なら、そのまま反映される。`drop_me` を残して、`replace_me` を戻した設定にして、計画を作り直す。

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
  }
}

resource "random_pet" "keep" {}

resource "random_pet" "replace_me" {
  length = 2
}

resource "random_pet" "drop_me" {}

resource "random_pet" "new" {}

resource "terraform_data" "update_me" {
  input = "v2"
}
```

```console
$ terraform plan -out=tfplan -no-color > /dev/null
$ sh check-plan.sh tfplan && terraform apply -no-color tfplan > apply.log; echo "終了コード: $?"
終了コード: 0
$ tail -1 apply.log
Apply complete! Resources: 1 added, 1 changed, 0 destroyed.
```

`new` を作り、`update_me` を更新するだけの計画なので、検査を通って、反映された。
