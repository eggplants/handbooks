# `-json`: 機械が読む形で出す

人が読む出力は、スクリプトで処理するには向かない。文言が変わると、`grep` で切り出していた行が見つからなくなる。`-json` を付けると、同じ内容を JSON で出せる。この形式は、プログラムが読み取りやすいように、項目の名前と構造が決まっている。

`-json` には二つの出し方がある。

| 出し方 | 使うコマンド | 形 |
|---|---|---|
| 経過を流す | `plan`、`apply`、`init`、`test`、`query` | 1 行に一つの JSON を、処理の順に出す |
| 結果をまとめて出す | `show`、`output`、`validate`、`version` など | 全体を一つの JSON にして出す |

この章の例では `jq` で JSON から必要な部分を取り出す。

```console
$ mkdir json-demo
$ cd json-demo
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

output "pet" {
  value = random_pet.a.id
}

output "token" {
  value     = var.token
  sensitive = true
}
```

## 経過を流す: `plan` と `apply`

`terraform plan -json` は、計画の作成中に起きたことを、1 行に一つの JSON として出す。`terraform plan -help` には、`-json` が載っていないが、`plan` も `apply` もこのオプションを受け付ける。

```console
$ export TF_VAR_token=s3cret
$ terraform plan -json | head -1
{"@level":"info","@message":"Terraform 1.17.3","@module":"terraform.ui","@timestamp":"2026-12-09T21:59:22.936164Z","terraform":"1.17.3","type":"version","ui":"1.3"}
```

どの行にも、`@level`、`@message`、`@module`、`@timestamp`、`type` がある。`@message` は、人が読む形式での、同じ内容である。`type` が、その行の種類を表す。この例のように状態が空のときの計画では、次の種類が出る。既存のリソースがあるときは、リフレッシュの経過を表す `refresh_start` と `refresh_complete` も出る。

```console
$ terraform plan -json | jq -r '.type' | sort | uniq -c
      1 change_summary
      1 outputs
      1 planned_change
      1 version
```

`planned_change` は、リソースごとの計画で、`change_summary` が、`Plan: 1 to add ...` に当たる集計である。それぞれの中身を取り出す。

```console
$ terraform plan -json | jq -c 'select(.type=="planned_change") | {addr: .change.resource.addr, action: .change.action}'
{"addr":"random_pet.a","action":"create"}
$ terraform plan -json | jq -c 'select(.type=="change_summary") | .changes'
{"add":1,"change":0,"import":0,"remove":0,"action_invocation":0,"action_fail":0,"operation":"plan"}
```

`apply -json` は、さらに `apply_start` と `apply_complete` を出す。`-json` では承認を聞けないので、`-auto-approve` か保存した計画が要る。どちらもなければ、`Plan file or auto-approve required` というエラーで終わる。

```console
$ terraform apply -auto-approve -json | jq -r '.type' | uniq
version
planned_change
change_summary
outputs
apply_start
apply_complete
change_summary
outputs
```

最後の `outputs` は出力値である。機密の出力値は `sensitive: true` と、値の型だけが出て、値は含まれない。

```console
$ terraform apply -auto-approve -json | jq -c 'select(.type=="outputs") | .outputs'
{"pet":{"sensitive":false,"action":"noop"},"token":{"sensitive":true,"action":"noop"}}
{"pet":{"sensitive":false,"type":"string","value":"renewed-anteater"},"token":{"sensitive":true,"type":"string"}}
```

エラーも JSON で出る。`type` が `diagnostic` の行である。変数に値を渡さずに実行して、エラーを起こす。`env -u TF_VAR_token` は、環境変数 `TF_VAR_token` を外して、そのあとのコマンドを実行する。

```console
$ env -u TF_VAR_token terraform plan -json -input=false | jq -c 'select(.type=="diagnostic") | .diagnostic | {severity, summary}'
{"severity":"error","summary":"No value for required variable"}
```

`-json` を付けても、終了コードは変わらない。エラーなら、0 以外で終わる。

```console
$ env -u TF_VAR_token terraform plan -json -input=false > /dev/null; echo $?
1
```

## 結果をまとめて出す

次のコマンドは結果を一つの JSON にまとめて出す。

```console
$ terraform version -json
{
  "format_version": "1.0",
  "terraform_version": "1.17.3",
  "platform": "linux_amd64",
  "provider_selections": {
    "registry.terraform.io/hashicorp/random": "3.9.1"
  },
  "terraform_outdated": false
}
$ terraform validate -json
{
  "format_version": "1.0",
  "valid": true,
  "error_count": 0,
  "warning_count": 0,
  "diagnostics": []
}
```

`valid` と `error_count` で、検証の結果が分かる。設定に誤りがあると、`diagnostics` に、場所と内容が入る。

```hcl
resource "random_pet" "x" {
  lenght = 2
}
```

```console
$ terraform validate -json | jq -c '{valid, error_count, diagnostics: [.diagnostics[] | {severity, summary}]}'
{"valid":false,"error_count":1,"diagnostics":[{"severity":"error","summary":"Unsupported argument"}]}
```

`terraform show -json` は、状態を JSON で出す。リソースの値は `values.root_module.resources` に並ぶ。

```console
$ terraform show -json | jq -c '.values.root_module.resources[] | {address, type, values}'
{"address":"random_pet.a","type":"random_pet","values":{"id":"renewed-anteater","keepers":null,"length":2,"prefix":null,"separator":"-"}}
```

保存した計画を渡すと、計画を JSON で出す（[「`-out`: 計画を保存して反映する」](plan-file.md)）。

`terraform output -json` は、出力値を、型と一緒に出す。

```console
$ terraform output -json
{
  "pet": {
    "sensitive": false,
    "type": "string",
    "value": "renewed-anteater"
  },
  "token": {
    "sensitive": true,
    "type": "string",
    "value": "s3cret"
  }
}
```

機密の出力値は、`sensitive: true` と書かれているが、値は、そのまま出る。`plan` や `apply` の画面とは違い、`output -json` は、値を隠さない。JSON を、ログや成果物に保存するときは、機密の値が含まれることに、気をつける。

文字列の出力値を、シェルの変数に入れたいときは、引用符を含まない形で出す `-raw` が使える。

```console
$ terraform output -raw pet; echo
renewed-anteater
```

## `-json` を出せるコマンド

`-json` を受け付ける主なコマンドは、次のとおりである。`plan` と `apply` は `-help` には載っていないが、使える。

| コマンド | JSON の内容 |
|---|---|
| `plan`、`apply` | 計画と反映の経過（行ごとの JSON） |
| `init` | 初期化の経過（行ごとの JSON） |
| `show` | 状態、または計画ファイルの内容 |
| `output` | 出力値の一覧、または一つ |
| `validate` | 検証の結果 |
| `version` | Terraform とプロバイダーのバージョン |
| `providers schema` | プロバイダーのスキーマ |
| `state show` | 一つのリソースの状態 |
| `state identities` | リソースのアイデンティティの一覧（`-json` が必須） |
| `modules` | モジュールの呼び出しの一覧 |
| `workspace list` | ワークスペースの一覧 |
| `metadata functions` | 組み込み関数の名前と、引数、戻り値の型 |
| `test` | テストの経過 |
| `query` | リソースの検出の結果（本書では扱わない） |

JSON には、`format_version` が入っているものが多い。出力の形が変わることがあるので、読むプログラムは形式のバージョンを確かめてから処理する。
