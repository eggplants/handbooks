# `backend`: 状態の置き場所を変える

状態の置き場所と、状態に対する操作（読み書き、ロック）を決めるのが、**バックエンド**である。既定は作業ディレクトリのファイルに書く `local` である。チームで共有するときは、状態を、全員が読み書きできる場所に置く。

バックエンドは `terraform` ブロックの中の `backend` ブロックに書く。ラベルがバックエンドの種類である。一つの設定に、書けるのは一つだけである。

## 主なバックエンド

| 種類 | 状態の置き場所 | ロック |
|---|---|---|
| `local` | ローカルのファイル | ある（ファイルのロック） |
| `s3` | Amazon S3 | `use_lockfile = true` のとき（`dynamodb_table` でも可だが、非推奨） |
| `gcs` | Google Cloud Storage | ある |
| `azurerm` | Azure Blob Storage | ある |
| `pg` | PostgreSQL | ある |
| `http` | HTTP のサーバー（REST） | `lock_address` と `unlock_address` を設定したとき |
| `kubernetes` | Kubernetes の Secret | ある |
| `consul` | Consul の KV ストア | ある |
| `remote` | HCP Terraform、Terraform Enterprise | ある |

`s3`、`gcs`、`azurerm` のように、クラウド事業者のストレージを使うものが、チームでは多く使われる。ほかに、`cos`、`oss`、`oci`、`inmem` がある。`inmem` は、テスト用で、プロセスの中だけに状態を持つ。HCP Terraform と Terraform Enterprise には、`backend` ブロックのかわりに、`terraform` ブロックの中の `cloud` ブロックでも接続できる（`backend "cloud"` とは書けない）。例には手元で動かせる `local` と `pg` を使う。

## `local`: ファイルの場所を変える

`local` バックエンドは状態を書くファイルの場所を、`path` で指定できる。

```console
$ mkdir backend-local
$ cd backend-local
```

```hcl
terraform {
  backend "local" {
    path = "states/dev.tfstate"
  }
}

resource "terraform_data" "demo" {
  input = "hello"
}
```

```console
$ terraform init -no-color | sed -n '/Initializing the backend/,/Terraform has been/p'
Initializing the backend...

Successfully configured the backend "local"! Terraform will automatically
use this backend unless the backend configuration changes.

Initializing provider plugins...
- terraform.io/builtin/terraform is built in to Terraform

Terraform has been successfully initialized!
$ terraform apply -auto-approve -no-color | grep -E 'Apply complete'
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
$ ls states
dev.tfstate
```

`terraform.tfstate` は作られず、`states/dev.tfstate` に、状態が書かれた。

バックエンドの設定に、変数や、`local` の値は使えない。`const` の変数も使えない。環境ごとに違う値は次に見る、部分設定で渡す。

## `pg`: PostgreSQL に状態を置く

`pg` バックエンドは PostgreSQL のテーブルに、状態を書く。接続先の文字列を、`conn_str` で指定する。この例は手元の、試験用のデータベースに接続する。

認証情報は設定ファイルに書かずに、`terraform init` の `-backend-config` で渡す。`backend` ブロックには引数を書かなくてもよい。足りない引数は `init` のときに受け取る。これを**部分設定**と呼ぶ。ただし、`-backend-config` で渡した値は `.terraform/` にも平文で保存される。環境変数で渡す方法は[「機密情報の扱い」](../secrets/README.md)で見る。

```console
$ cd ..
$ mkdir backend-pg
$ cd backend-pg
```

最初はバックエンドを指定せずに、ローカルの状態を作る。

```hcl
resource "terraform_data" "demo" {
  input = "hello"
}
```

```console
$ terraform apply -auto-approve -no-color | grep -E 'Apply complete'
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
$ ls
main.tf  terraform.tfstate
```

`pg` バックエンドを設定に足して、状態を移す。

```hcl
terraform {
  backend "pg" {}
}

resource "terraform_data" "demo" {
  input = "hello"
}
```

`terraform init` に、`-backend-config` で、接続先を渡す。バックエンドが変わったので、`init` は、既存の状態を新しいバックエンドへ移すかを尋ねる。`yes` と答える。

```console
$ terraform init -backend-config="conn_str=postgres://alice:example@localhost:55432/terraform?sslmode=disable" -no-color
Initializing the backend...
Do you want to copy existing state to the new backend?
  Pre-existing state was found while migrating the previous "local" backend to the
  newly configured "pg" backend. No existing state was found in the newly
  configured "pg" backend. Do you want to copy this state to the new "pg"
  backend? Enter "yes" to copy and "no" to start with an empty state.

  Enter a value: yes


Successfully configured the backend "pg"! Terraform will automatically
use this backend unless the backend configuration changes.

Initializing provider plugins...
- terraform.io/builtin/terraform is built in to Terraform

Terraform has been successfully initialized!

You may now begin working with Terraform. Try running "terraform plan" to see
any changes that are required for your infrastructure. All Terraform commands
should now work.

If you ever set or change modules or backend configuration for Terraform,
rerun this command to reinitialize your working directory. If you forget, other
commands will detect it and remind you to do so if necessary.
```

状態は PostgreSQL に移った。ローカルの `terraform.tfstate` の大きさ（バイト数）を調べる。

```console
$ wc -c terraform.tfstate
0 terraform.tfstate
```

ローカルの `terraform.tfstate` は空のファイルになった。以後の `terraform` のコマンドは新しいバックエンドから、状態を読む。

```console
$ terraform state list
terraform_data.demo
$ terraform plan -no-color | grep 'No changes'
No changes. Your infrastructure matches the configuration.
```

データベースを見ると、`states` テーブルに、状態が JSON として入っている。

```console
$ psql "postgres://alice:example@localhost:55432/terraform?sslmode=disable" -c "select name, length(data) as bytes from terraform_remote_state.states"
  name   | bytes
---------+-------
 default |   862
(1 row)
```

`name` の `default` はワークスペースの名前である（[「`workspace`: 同じ設定で状態を分ける」](workspace.md)）。

## 設定を変えたとき

`backend` の設定を変えたら、`terraform init` を実行し直す。`init` は、変更を見つけて、状態を、新しい場所へ移すか、移さずに設定だけを切り替えるかを、選ばせる。

| オプション | 働き |
|---|---|
| `-migrate-state` | 状態を、新しいバックエンドへ移す |
| `-reconfigure` | 状態を移さずに、バックエンドの設定だけを切り替える |
| `-backend-config=...` | バックエンドの引数を、コマンドラインで渡す。ファイルの指定もできる |
| `-backend=false` | バックエンドの初期化を、省く |

`-backend-config` は、環境ごとに違う値（バケット名、接続先）や、設定ファイルに書きたくない値を渡すときに使う。`-backend-config=prod.hcl` のように、`名前 = 値` を書いたファイルも指定できる。

状態を、リモートのバックエンドに置くと、状態を読めるのは、バックエンドへのアクセスを持つ人だけになる。状態に機密情報が含まれる前提で、バックエンド側のアクセス制限と暗号化を整える（[「機密情報の扱い」](../secrets/README.md)）。
