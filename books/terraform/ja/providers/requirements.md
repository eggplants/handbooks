# `required_providers`: プロバイダーの要件を書く

`terraform` ブロックの `required_providers` は、この設定が必要とするプロバイダーを宣言する。ソースアドレスと、受け入れるバージョンの範囲を書く。

```console
$ mkdir requirements
$ cd requirements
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
      version = ">= 2.9, < 3.0"
    }
  }
}
```

キーの `random` と `local` は**ローカル名**である。ローカル名はこの設定の中で、プロバイダーを指す名前になる。リソースの種類の名前の先頭（`random_pet` の `random`）と、`provider` ブロックの名前は、ローカル名と一致させる。ローカル名は慣習として、プロバイダーの型の名前と同じにする。

`source` は、プロバイダーのソースアドレスである。`version` は、受け入れるバージョンの範囲で、[「型制約とバージョン制約」](../expr/constraints.md)で見た書き方を使う。

Terraform 1.17.0 からは、`const = true` を付けた変数と、その変数だけから作ったローカル値を、`source` と `version` に書ける。ふつうの変数を書くと、`Only literal values and const variables can be evaluated during init.` というエラーになる。`const` の使い方は、モジュールの取得元で見る（[「`source`: モジュールの取得元」](../modules/source.md)）。

## 書かなかったとき

`required_providers` に書かないプロバイダーも、リソースの種類の名前から推測されて、使える。`random_pet` を使うと、Terraform は、`random` というローカル名で、`hashicorp/random` を探す。

```hcl
resource "random_pet" "name" {}
```

```console
$ terraform init -no-color | grep -E 'Finding|Installing|Installed'
- Finding latest version of hashicorp/random...
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (signed by HashiCorp)
```

`version` を書かなかったので、`Finding latest version` と表示され、最新のバージョンが選ばれた。推測されるのは、`hashicorp/` の名前空間のプロバイダーと、組み込みの `terraform` プロバイダーだけである。ほかの提供元のプロバイダーは `required_providers` で `source` を明示しなければ、見つけられない。

`required_providers` は、書いておくほうがよい。設定が必要とするプロバイダーを、読む人が `terraform` ブロックで確かめられる。バージョンの範囲を決めておくと、新しいメジャーバージョンが出ても、ある日突然、動作が変わることがない。

## バージョンの決まり方

`terraform init` は、すべてのバージョン制約を満たす、最新のバージョンを選ぶ。設定が、モジュールを呼び出しているときは、モジュールの中の `required_providers` も合わせて、共通で満たせるバージョンを選ぶ。共通で満たせるバージョンがなければ、`init` はエラーになる。

選んだバージョンは `.terraform.lock.hcl` に記録される。次回の `init` は記録されたバージョンを使う。新しいバージョンを取り込む方法は、[「ロックファイルとアップグレード」](lock.md)で見る。

## ソースアドレスの形

| 書き方 | 意味 |
|---|---|
| `hashicorp/random` | `registry.terraform.io` の `hashicorp` 名前空間の `random` |
| `registry.terraform.io/hashicorp/random` | 上と同じ（完全な形） |
| `example.com/acme/widget` | 別のレジストリのホスト（`example.com`）の `acme/widget` |

完全な形の先頭がホスト名である。ホスト名を持つレジストリは、自前で立てられる。プロバイダーを、組織の中のミラーから取得する設定は、[「CLI 設定ファイル」](../appendix/cli-config.md)で扱う。
