# 基本的な使い方

Terraform の作業は設定ファイルを書き、`terraform init`、`terraform plan`、`terraform apply` の順にコマンドを実行して、できたものを確かめる往復である。作ったものが要らなくなれば、`terraform destroy` で片づける。

![書く、init、plan、apply の順に進み、直したくなったら書く段階に戻る。要らなくなったら destroy で片づける](../images/workflow.svg)

`terraform init` は作業ディレクトリごとに最初に一度だけ実行する準備で、`plan` と `apply` が日々の作業の中心になる。`plan` は何も変えずに計画を見せるだけなので、何度実行しても安全である。実際に変えるのは `apply` と `destroy` の二つだけである。

## 作業ディレクトリ

Terraform はコマンドを実行したディレクトリ（作業ディレクトリ）にある `*.tf` ファイルを、すべて読んで一つの設定として扱う。サブディレクトリの中は読まない。ファイルの名前や分け方は自由で、`main.tf` は慣習の名前にすぎない。一つの作業ディレクトリが一つの設定にあたり、これをルートモジュールと呼ぶ。モジュールの詳細は[「モジュール」](../modules/README.md)の章で扱う。

コマンドを実行すると、作業ディレクトリにファイルが増えていく。

| ファイル | 作るコマンド | バージョン管理 |
|---|---|---|
| `.terraform/` | `init` | 入れない |
| `.terraform.lock.hcl` | `init` | 入れる |
| `terraform.tfstate` | `apply` | 入れない |

`.terraform/` には取得したプロバイダーとモジュールが入る。`.terraform.lock.hcl` に記録するのは、選んだプロバイダーのバージョンとハッシュである。`terraform.tfstate` は状態ファイルで、管理しているものの記録が入る。状態ファイルの扱いは[「状態」](../state/README.md)の章で詳しく見る。パスワードのような値が入りうるので、バージョン管理には入れない。

## この章の例

この章は乱数で二語の名前を作る `random_pet` と、その名前を書いた文章をファイルに書き出す `local_file` を使う。どちらも `hashicorp` が配布しているプロバイダーで、手元のファイルしか触らない。クラウドのアカウントは要らず、失って困るものも作らない。

次のページから、準備の `terraform init`、書いた設定の点検にあたる `terraform fmt` と `terraform validate`、計画を見る `terraform plan`、反映する `terraform apply`、片づける `terraform destroy` の順に進む。
