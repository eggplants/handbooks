# 機密情報の扱い

パスワード、トークン、秘密鍵。設定が扱う値の中には、外に漏れてはならないものがある。Terraform には、機密情報を守る仕組みがいくつかあるが、どれも守る範囲が違う。機密情報がどこに残り、何で守れて、何で守れないかを、実際に確かめる。

## 機密情報はどこに残るか

`sensitive = true` は、値を画面に出さないための印だった（[「`validation` / `sensitive` / `nullable`: 入力の条件を決める」](../values/validation.md)）。値そのものは状態ファイルに、平文で書かれる。パスワードを生成する `random_password` リソースで確かめる。

```console
$ mkdir stored
$ cd stored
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

resource "random_password" "db" {
  length = 16
}
```

```console
$ terraform apply -auto-approve -no-color | grep -E 'result|Apply complete'
      + result      = (sensitive value)
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
```

`result` は `(sensitive value)` と表示され、画面からは見えない。状態ファイルを見ると、値は残っている。

```console
$ jq -r '.resources[0].instances[0].attributes.result' terraform.tfstate
8EkN8:<<&xy)K<{f
```

`random_password` が作った値がそのまま読める。状態ファイルを手に入れた人は、この値を読める。機密情報は次の場所に残る。

| 場所 | 残るもの |
|---|---|
| 状態ファイル | リソースの属性（`sensitive` でも平文） |
| 計画ファイル（`terraform plan -out`） | 計画に含まれる値 |
| `terraform output -json`、`terraform show -json` | 状態の値 |
| `.terraform/terraform.tfstate` | `-backend-config` で渡したバックエンドの引数（接続文字列、パスワード） |
| ログ（`TF_LOG`） | 実行したコマンドの引数（`-var` の値） |
| シェルの履歴、プロセスの一覧 | `-var` で渡した値 |

状態ファイルは機密情報を含む前提で、保存先のアクセス制限と暗号化で守る（[「`backend`: 状態の置き場所を変える」](../state/backend.md)）。`.gitignore` に `*.tfstate` と `*.tfstate.*` を書いて、バージョン管理に入れない。

### バックエンドの接続情報

`terraform init` は、バックエンドの設定を、作業ディレクトリの `.terraform/terraform.tfstate` に保存する。`-backend-config` で渡した値もここに入る。`pg` バックエンドの接続文字列で確かめる。接続先は[「`backend`: 状態の置き場所を変える」](../state/backend.md)と同じ、試験用のデータベースである。

```console
$ cd ..
$ mkdir backend-secret
$ cd backend-secret
```

```hcl
terraform {
  backend "pg" {}
}
```

```console
$ terraform init -no-color -backend-config="conn_str=postgres://alice:example@localhost:55432/terraform?sslmode=disable" -backend-config=schema_name=secret_demo | grep 'Successfully configured'
Successfully configured the backend "pg"! Terraform will automatically
$ grep conn_str .terraform/terraform.tfstate
      "conn_str": "postgres://alice:example@localhost:55432/terraform?sslmode=disable",
```

接続文字列はパスワードも含めて、平文で保存された。`.terraform/` をキャッシュや成果物に含める CI では、この値も一緒に運ばれる。

バックエンドの引数には、環境変数から読めるものがある。`pg` バックエンドの `conn_str` は `PG_CONN_STR`、`schema_name` は `PG_SCHEMA_NAME` である。環境変数で渡すと、保存される値は `null` になる。

```console
$ rm -r .terraform
$ export PG_CONN_STR=postgres://alice:example@localhost:55432/terraform?sslmode=disable
$ export PG_SCHEMA_NAME=secret_demo
$ terraform init -no-color | grep 'Successfully configured'
Successfully configured the backend "pg"! Terraform will automatically
$ grep conn_str .terraform/terraform.tfstate
      "conn_str": null,
```

パスワードは `.terraform/` にも残らない。ただし、`terraform` のコマンドを実行するたびに、これらの環境変数が要る。

ログ（`TF_LOG`）に残る値は、[「環境変数」](../appendix/env.md)で確かめている。

## 状態に残さない: 一時的な値

機密情報を状態にも計画にも書かない、という守り方もある。Terraform には、そのための仕組みが三つある。

- `ephemeral` ブロック（一時的なリソース）。`plan` や `apply` の実行中だけ存在する値を作る。
- 書き込み専用の属性（write-only 属性）。リソースに値を渡すが、状態には記録されない。プロバイダーは、慣習として、名前を `_wo` で終わらせる。
- `ephemeral = true` の入力変数と、子モジュールの出力値。

一時的な値は、使える場所が限られている。書き込み専用の属性や、ほかの一時的なリソースの設定など、状態に残らない場所にだけ渡せる。

`tls` プロバイダーで確かめる。秘密鍵を一時的なリソースで作り、書き込み専用の属性で、証明書の作成に渡す。

```console
$ cd ..
$ mkdir ephemeral
$ cd ephemeral
```

```hcl
terraform {
  required_providers {
    tls = {
      source  = "hashicorp/tls"
      version = "~> 4.4"
    }
  }
}

ephemeral "tls_private_key" "key" {
  algorithm   = "ECDSA"
  ecdsa_curve = "P256"
}

resource "tls_self_signed_cert" "cert" {
  private_key_pem_wo         = ephemeral.tls_private_key.key.private_key_pem
  private_key_pem_wo_version = 1

  subject {
    common_name = "example.test"
  }

  validity_period_hours = 24
  allowed_uses          = ["server_auth"]
}
```

`ephemeral "tls_private_key" "key"` が、一時的なリソースである。参照は `ephemeral.tls_private_key.key` と書く。`tls_self_signed_cert` の `private_key_pem_wo` が書き込み専用の属性で、一時的な値を受け取れる。

```console
$ terraform apply -auto-approve -no-color | grep -E 'Creat|Apply complete'
tls_self_signed_cert.cert: Creating...
tls_self_signed_cert.cert: Creation complete after 0s [id=308622269901153250267523606055497688163]
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
```

状態ファイルに、秘密鍵が残っているかを調べる。

```console
$ grep -c 'PRIVATE KEY' terraform.tfstate
0
```

`0` で、秘密鍵は状態ファイルに書かれていない。同じことを、一時的ではないリソース `tls_private_key` で行うと、秘密鍵が状態に残る。ここでは、次の設定を `terraform init` と `terraform apply` で反映してから調べる。

```console
$ cd ..
$ mkdir stored-key
$ cd stored-key
```

```hcl
terraform {
  required_providers {
    tls = {
      source  = "hashicorp/tls"
      version = "~> 4.4"
    }
  }
}

resource "tls_private_key" "key" {
  algorithm   = "ECDSA"
  ecdsa_curve = "P256"
}
```

```console
$ grep -c 'PRIVATE KEY' terraform.tfstate
3
```

## 一時的な値の使い方の決まり

一時的な値は状態に残らない場所にしか渡せない。残る場所に渡そうとすると、エラーになる。

```console
$ cd ..
$ mkdir misuse
$ cd misuse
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

ephemeral "random_password" "db" {
  length = 16
}

resource "terraform_data" "x" {
  input = ephemeral.random_password.db.result
}
```

```console
$ terraform plan
╷
│ Error: Invalid use of ephemeral value
│
│   with terraform_data.x,
│   on main.tf line 15, in resource "terraform_data" "x":
│   15:   input = ephemeral.random_password.db.result
│
│ Ephemeral values are not valid for "input", because it is not a write-only
│ attribute and must be persisted to state.
╵
```

`terraform_data` の `input` は値を状態に記録する属性なので、一時的な値を渡せない。

書き込み専用の属性は、値が状態に残らないので、あとから値が変わったことを、Terraform が検出できない。値を更新したいときは、対になる属性（慣習として `_wo_version` で終わる名前で、先の例では `private_key_pem_wo_version`）の数を上げる。Terraform はその数の変化を見て、更新が必要だと判断する。

入力変数にも `ephemeral = true` を付けられる。値は状態にも計画にも書かれない。渡せる場所は一時的なリソースと同じ規則に従う。

```hcl
variable "api_token" {
  type      = string
  ephemeral = true
}
```

子モジュールの出力値にも `ephemeral = true` を付けられる。ルートモジュールの出力値には付けられない。

## 守り方の選び方

| 守りたいこと | 使うもの |
|---|---|
| 画面に、値を出したくない | `sensitive = true` |
| 状態ファイルを読まれたときも、値を守りたい | 状態の保存先の暗号化とアクセス制限 |
| 値を、状態にも計画にも残したくない | `ephemeral` と、書き込み専用の属性 |
| 値を、設定ファイルに書きたくない | 環境変数、または、シークレット管理の一時的なリソース |

書き込み専用の属性と一時的なリソースは、プロバイダーが対応している必要がある。使えるかどうかはプロバイダーのドキュメントで確かめる。対応していないリソースに渡す値は、`sensitive` で画面から隠すだけでは足りない。状態の保存先を守る必要がある。
