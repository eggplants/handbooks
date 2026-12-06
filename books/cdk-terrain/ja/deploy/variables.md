# `--var` / `--var-file`: 変数を渡す

スタックに `TerraformVariable` があれば、値をコマンドラインから渡せる。`diff`、`deploy`、`destroy` で使えるオプションである。

```console
$ cd ~/multi
$ cdktn diff base --var region=eu-west-1
          - region=us-east-1
          + region=eu-west-1
Plan: 1 to add, 0 to change, 1 to destroy.
```

`--var` は、`名前=値` の形で、何度でも書ける。変数が多いときは、`--var-file` でファイルを渡す。

```console
$ printf 'region = "ap-south-1"\n' > prod.tfvars
$ cdktn diff base --var-file prod.tfvars
          - region=us-east-1
          + region=ap-south-1
Plan: 1 to add, 0 to change, 1 to destroy.
```

## 自動で読み込まれるファイル

`cdktn` は、プロジェクトのルートにある `terraform.tfvars`、`terraform.tfvars.json`、`*.auto.tfvars`、`*.auto.tfvars.json` を、自動で読み込む。`--var-file` で渡さなくてよい。

```console
$ printf 'region = "from-root-tfvars"\n' > terraform.tfvars
$ cdktn diff base
          - region=us-east-1
          + region=from-root-tfvars
Plan: 1 to add, 0 to change, 1 to destroy.
$ rm terraform.tfvars
```

Terraform の作業ディレクトリは `cdktf.out/stacks/<名前>/` だが、`cdktn` は、プロジェクトのルートのファイルを、絶対パスにして `-var-file` として渡す。スタックのディレクトリの `terraform.tfvars` も、Terraform が自動で読む。同じ変数が両方にあれば、`-var-file` で渡したルートのファイルの値が使われる。`cdktf.out/` は合成のたびに書き出されるディレクトリなので、値のファイルはルートに置く。

## 値の優先順位

同じ変数を複数の方法で渡したときは、`cdktn` が Terraform に渡す順番で決まる。`--var` が先、自動で読み込まれるファイルと `--var-file` がそのあとで、Terraform は後ろに書かれたものを優先する。つまり、`--var` と `--var-file` で同じ変数を渡すと、書く順番に関わらず、`--var-file` の値が使われる。

```console
$ cdktn diff base --var-file ./prod.tfvars --var region=x
          - region=us-east-1
          + region=ap-south-1
```

環境変数 `TF_VAR_<名前>` も使える。これは `cdktn` を通さず、Terraform が直接読む。

```console
$ TF_VAR_region=from-env cdktn diff base
          - region=us-east-1
          + region=from-env
```

## 変数を使う場面

`TerraformVariable` は、合成の時点では値が決まらず、Terraform が反映するときに決まる値に使う。合成の時点で決められる値は、TypeScript の変数として持つと、型の検査とテストの対象になる。`TerraformVariable` の書き方は[「変数、出力、ローカル値」](../code/variables.md)で説明する。
