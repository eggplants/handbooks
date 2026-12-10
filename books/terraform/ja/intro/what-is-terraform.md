# `terraform` とはなにか

`terraform` は、インフラの構成をファイルに宣言し、実際にあるものとの差を計算して、その差を埋める操作を実行するコマンドラインツールである。サーバーやネットワークのようなクラウドの資源だけでなく、DNS のレコードや設定ファイルのように、API かファイルで操作できるものなら管理の対象にできる。本書の実行例はどこでも再現できるように、ファイルや乱数、時刻のように手元で完結するものを対象にしている。

## 開発元とライセンス

開発は [`hashicorp/terraform`](https://github.com/hashicorp/terraform) で行われている。実装言語は Go で、配布されるのは単一の実行ファイルである。

ライセンスは Business Source License 1.1（BUSL-1.1）である。バージョン 1.5 までは Mozilla Public License 2.0 で配布されていて、1.6.0（2023 年 10 月 4 日リリース）から BUSL に変わった。`LICENSE` に書かれたライセンサーは International Business Machines Corporation（IBM）である。

BUSL は複製、改変、再配布、非本番の利用を許し、`LICENSE` の「Additional Use Grant」で本番の利用も許している。ただし、有償版の Terraform と機能が大きく重なる有償の製品を、第三者にホスティングや組み込みの形で提供することは許していない。無償で提供する製品は、競合にあたらない。同じ `LICENSE` は、組織の内部でホスティングしたり使ったりすることも、競合にあたらないと明記している。ここでいう組織には、共通の支配下にある関連会社も含まれる。各バージョンは公開から 4 年後に MPL 2.0 に変わる。個々の事例が条件に当たるかどうかは、`LICENSE` と、そこから案内されている FAQ（<https://www.hashicorp.com/license-faq>）で確かめてほしい。

MPL-2.0 で開発されている [OpenTofu](https://github.com/opentofu/opentofu) という別のプロジェクトもある。設定の書き方やコマンドは Terraform に近いが、別のソフトウェアなので、本書は Terraform だけを扱う。

## 三つの部品

Terraform は、三つの部品に分けて考えると見通しがよい。

![設定言語で書いた設定を、コアが計画にして、プロバイダーが外の世界に反映する流れ](../images/core-providers.svg)

- 設定言語: HCL（HashiCorp Configuration Language）で `*.tf` ファイルに書く。何を作るかと、その値、ものどうしの参照を書く。
- コア: `terraform` の実行ファイル本体である。設定と状態を読み、参照から依存関係のグラフを作り、計画を立て、順番に実行する。コアに、AWS や Docker のような個別のサービスについての知識はない。
- プロバイダー: 個別のサービスの API を呼ぶ、別の実行ファイルである。コアと gRPC で通信し、「このリソースを作る」「このリソースを読む」という要求を、サービスの API 呼び出しに変える。

コアとプロバイダーが分かれているので、新しいサービスに対応するのに、`terraform` 本体を入れ替える必要はない。プロバイダーは、`terraform init` が [Terraform Registry](https://registry.terraform.io) などの配布元から取得して、作業ディレクトリの `.terraform/` に置く。本書の実行例が使うのは、HashiCorp が配布している `local`、`random`、`null`、`time`、`tls`、`http`、`external`、`archive` のプロバイダーと、プロバイダーの取得が要らない、組み込みの `terraform_data` である。いずれも、クラウドのアカウントは要らない。

## 設定を書いて計画を見る

最小の設定で、計画を見てみよう。次の `main.tf` は `terraform_data` というリソースを一つ宣言する。

```hcl
resource "terraform_data" "greeting" {
  input = "Hello, Terraform"
}
```

`terraform init` で作業ディレクトリを初期化したあと、`terraform plan` を実行する。

```console
$ terraform plan

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  + create

Terraform will perform the following actions:

  # terraform_data.greeting will be created
  + resource "terraform_data" "greeting" {
      + id     = (known after apply)
      + input  = "Hello, Terraform"
      + output = (known after apply)
    }

Plan: 1 to add, 0 to change, 0 to destroy.

───────────────────────────────────────────────────────────────────────────────

Note: You didn't use the -out option to save this plan, so Terraform can't
guarantee to take exactly these actions if you run "terraform apply" now.
```

`# terraform_data.greeting will be created` の行は、このリソースが新しく作られることを示す。先頭の `+` は作成を表す。`id` と `output` は、作ったあとで値が決まる項目で、`(known after apply)` と出る。末尾の `Plan: 1 to add, 0 to change, 0 to destroy.` が計画の要約である。この時点では何も作られていない。`terraform plan` は、実際の変更を行わずに、計画だけを表示する。

計画の読み方と、実際に反映する `terraform apply` は、[「基本的な使い方」](../basics/README.md)で順に扱う。
