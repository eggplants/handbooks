# プロバイダー

Terraform の本体はクラウドや SaaS のことを何も知らない。リソースを作るための API の呼び出し方は、**プロバイダー**と呼ぶプラグインが知っている。本体は設定を読んで依存関係を解き、プロバイダーに「このリソースを作って」と頼む。プロバイダーは頼まれた内容を、対象のサービスの API の呼び出しに変える。

![init はレジストリからプロバイダーを取得して .terraform/providers/ に置き、ロックファイルに記録する。plan や apply では、本体がそのプロバイダーを子のプロセスとして起動して依頼し、プロバイダーがサービスの API を呼び出す](../images/provider-install.svg)

プロバイダーは Terraform 本体とは別の実行ファイルである。本体はプロバイダーを子のプロセスとして起動し、通信を介して依頼を送る。プロバイダーが提供するのは、リソース、データソース、関数、一時的なリソース、アクションなどである。リソースの種類の名前はプロバイダーの名前で始まる。`random_pet` は `random` プロバイダー、`local_file` は `local` プロバイダーのリソースである。

## プロバイダーを導入する

プロバイダーは、`terraform init` が、レジストリからダウンロードして、作業ディレクトリの `.terraform/` に置く。どのプロバイダーが必要かは、設定の中の `required_providers` に書く。

```console
$ mkdir providers
$ cd providers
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

resource "random_pet" "name" {}
```

```console
$ terraform init -no-color | sed -n '/Initializing provider/,/Terraform has been/p'
Initializing provider plugins...
- Finding hashicorp/random versions matching "~> 3.9"...
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (signed by HashiCorp)

Terraform has created a lock file .terraform.lock.hcl to record the provider
selections it made above. Include this file in your version control repository
so that Terraform can guarantee to make the same selections by default when
you run "terraform init" in the future.

Terraform has been successfully initialized!
```

`hashicorp/random` は、プロバイダーの**ソースアドレス**である。ダウンロード元のレジストリのホスト名、名前空間、プロバイダーの名前を、スラッシュでつないだ形をしていて、ホスト名を省くと、`registry.terraform.io` になる。`hashicorp/random` は、`registry.terraform.io/hashicorp/random` の略記である。

ダウンロードしたプロバイダーは、`.terraform/providers/` の下に、ソースアドレスとバージョンのとおりのディレクトリ構成で置かれる。

```console
$ find .terraform/providers -type f
.terraform/providers/registry.terraform.io/hashicorp/random/3.9.1/linux_amd64/terraform-provider-random_v3.9.1_x5
.terraform/providers/registry.terraform.io/hashicorp/random/3.9.1/linux_amd64/LICENSE.txt
$ ls -lh .terraform/providers/registry.terraform.io/hashicorp/random/*/linux_amd64
total 18M
-rw-r--r-- 1 alice alice 17K Dec  9 21:28 LICENSE.txt
-rwxr-xr-x 1 alice alice 18M Dec  9 21:28 terraform-provider-random_v3.9.1_x5
```

`terraform-provider-random_v3.9.1_x5` が、プロバイダーの実行ファイルである。`terraform apply` のときに、本体がこのファイルを起動する。

使っているプロバイダーのバージョンは `terraform version` で、設定が必要とするプロバイダーは `terraform providers` で確かめられる。

```console
$ terraform version
Terraform v1.17.3
on linux_amd64
+ provider registry.terraform.io/hashicorp/random v3.9.1
$ terraform providers

Providers required by configuration:
.
└── provider[registry.terraform.io/hashicorp/random] ~> 3.9
```

`terraform providers` は、設定が必要とするプロバイダーを、モジュールごとの木の形で示す。モジュールを使うと、ここに子のモジュールの要件も並ぶ（[「モジュール」](../modules/README.md)）。

## プロバイダーの設定

認証情報やリージョンのように、プロバイダーごとの設定は `provider` ブロックに書く。`provider` ブロックの引数はプロバイダーによって異なる。本書で使うプロバイダーは、設定なしで動くので、ここでは書かない。

同じプロバイダーの設定を、複数使い分けたいときは、`alias` を付ける。リソースは `provider` メタ引数で、使う設定を選ぶ。リージョンの違う二つの環境に、同じ設定でリソースを作るときなどに使う。

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
  }
}

provider "random" {}

provider "random" {
  alias = "second"
}

resource "random_pet" "first" {}

resource "random_pet" "other" {
  provider = random.second
}
```

```console
$ terraform plan -no-color | grep -E '^  # |^Plan:'
  # random_pet.first will be created
  # random_pet.other will be created
Plan: 2 to add, 0 to change, 0 to destroy.
```

`alias` のない設定はそのプロバイダーの既定の設定になる。`provider = random.second` と書いたリソースだけが別名の設定を使う。

モジュールの中のリソースに、別名の設定を渡す方法は[「`module`: 設定を部品にまとめる」](../modules/module.md)で見る。

## どこでどのプロバイダーを探すか

プロバイダーの一覧と、使い方のドキュメントは、Terraform Registry（`registry.terraform.io`）にある。ソースアドレスの名前空間が提供者を表す。`hashicorp/` は、HashiCorp が管理するプロバイダーである。ほかの組織やコミュニティが公開しているプロバイダーも、同じレジストリから入手できる。

プロバイダーは実行ファイルとして、手元で動く。公式でない提供元のものを使うときは、提供元と、公開されている内容を確かめてから使う。
