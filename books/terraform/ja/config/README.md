# 設定ファイルの構造

Terraform の設定は `*.tf` ファイルに HCL（HashiCorp Configuration Language）で書く。

## 作業ディレクトリのファイルは一つの設定になる

作業ディレクトリにある `*.tf` ファイルはすべて読まれて、一つの設定になる。ファイルをいくつに分けても、何を書いてもよい。順番にも意味がない。別のファイルに書いたものを参照できるし、同じファイルの後ろに書いたものも参照できる。ファイルの名前は自由だが、例外が二つある。`override.tf` と `*_override.tf` は、ほかのファイルの設定を上書きするファイルとして別に扱われ、名前が `.` で始まるファイルと `~` で終わるファイルは読まれない（[「作業ディレクトリのファイル」](../appendix/files.md)）。

次の設定は二つのファイルに分けた。`main.tf` は、`pet.tf` に書いた `random_pet` を参照していて、しかも参照のほうが先に書いてある。

```console
$ mkdir split
$ cd split
```

```hcl
resource "local_file" "greeting" {
  filename = "${path.module}/greeting.txt"
  content  = "Hello, ${random_pet.name.id}!\n"
}
```

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
    local = {
      source  = "hashicorp/local"
      version = "~> 2.9"
    }
  }
}

resource "random_pet" "name" {
  length = 2
}
```

```console
$ terraform plan

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  + create

Terraform will perform the following actions:

  # local_file.greeting will be created
  + resource "local_file" "greeting" {
      + content              = (known after apply)
      + content_base64sha256 = (known after apply)
      + content_base64sha512 = (known after apply)
      + content_md5          = (known after apply)
      + content_sha1         = (known after apply)
      + content_sha256       = (known after apply)
      + content_sha512       = (known after apply)
      + directory_permission = "0777"
      + file_permission      = "0777"
      + filename             = "./greeting.txt"
      + id                   = (known after apply)
    }

  # random_pet.name will be created
  + resource "random_pet" "name" {
      + id        = (known after apply)
      + length    = 2
      + separator = "-"
    }

Plan: 2 to add, 0 to change, 0 to destroy.

───────────────────────────────────────────────────────────────────────────────

Note: You didn't use the -out option to save this plan, so Terraform can't
guarantee to take exactly these actions if you run "terraform apply" now.
```

`local_file.greeting` と `random_pet.name` の、どちらも計画に出てくる。

ファイルの分け方に決まりはない。よくある分け方を挙げる。

| ファイル | 置くもの |
|---|---|
| `main.tf` | リソースやデータソースなど、設定の中心 |
| `variables.tf` | `variable` ブロック |
| `outputs.tf` | `output` ブロック |
| `providers.tf`、`versions.tf` | `terraform` ブロック（バージョンの要件）と `provider` ブロック |

小さな設定なら `main.tf` 一つでよい。大きくなってきたら、役割か、管理する対象のまとまりで分ける。サブディレクトリのファイルは読まれない（`terraform test` が読む `tests/` ディレクトリを除く）。サブディレクトリに置いたものを使うときは、モジュールとして呼び出す（[「モジュール」](../modules/README.md)）。

## ファイルの種類

Terraform が作業ディレクトリで読むファイルは、拡張子で決まる。

| 拡張子 | 内容 |
|---|---|
| `.tf` | HCL で書いた設定 |
| `.tf.json` | JSON で書いた設定。HCL と同じ意味になる |
| `.tfvars`、`.tfvars.json` | 変数の値。自動で読まれるのは `terraform.tfvars`、`*.auto.tfvars` と、その `.json` だけで、ほかは `-var-file` で渡す（[「変数の値の渡し方と優先順位」](../values/passing.md)） |
| `.tftest.hcl`、`.tftest.json` | `terraform test` のテスト（[「`terraform test`: 設定をテストする」](../test/README.md)） |
| `.tfquery.hcl`、`.tfquery.json` | `terraform query` の検索（本書では扱わない） |
| `.tfmigrate.hcl` | 状態の移行（本書では扱わない） |
| `.terraform.lock.hcl` | プロバイダーのバージョンの記録 |

## ブロックの種類

設定の中身はブロックの並びである。トップレベルに置けるブロックを挙げる。

| ブロック | 役割 | 章 |
|---|---|---|
| `terraform` | Terraform 自体の設定（必要なバージョン、プロバイダー、バックエンド） | [「プロバイダー」](../providers/README.md)、[「状態」](../state/README.md) |
| `provider` | プロバイダーの設定 | [「プロバイダー」](../providers/README.md) |
| `resource` | 管理するものの宣言 | [「リソースとデータソース」](../resources/README.md) |
| `data` | 既存の情報の読み取り | [「リソースとデータソース」](../resources/README.md) |
| `ephemeral` | 計画と反映のあいだだけ存在する値（一時的なリソース） | [「機密情報の扱い」](../secrets/README.md) |
| `variable`、`locals`、`output` | 入力、名前を付けた式、出力 | [「変数と出力」](../values/README.md) |
| `module` | ほかの設定を部品として呼び出す | [「モジュール」](../modules/README.md) |
| `moved`、`import`、`removed` | 状態の組み替え | [「状態の組み替え」](../refactor/README.md) |
| `check` | 設定の外の事情を確かめる | [「`precondition` / `postcondition` / `check`: 前提と結果を確かめる」](../resources/conditions.md) |
| `action` | リソースの外で動かす操作 | [「`action`: アクションとプロビジョナー」](../actions/README.md) |

次のページから、ブロックと引数の書き方を見る。
