# `--local` / `--target`: 状態の置き場所と実行エンジンを決める

`cdktn init` の二つのオプションは、プロジェクトを作った直後には目立たないが、あとから変えるときにファイルを何か所も直すことになる。状態（state）を保存する場所と、プロジェクトが動かす CLI を決めるからである。

## `--local`: 状態をプロジェクトのディレクトリに置く

Terraform と OpenTofu は、作ったリソースの記録を状態として保存し、次の実行で計画を立てるときの手がかりにする。保存先は設定の `terraform` ブロックの `backend` で決まる。

`--local` を付けると、状態はプロジェクトのディレクトリの `terraform.<スタック名>.tfstate` というファイルに保存される。合成した設定の `backend` で確かめられる。

```console
$ cd ~/hello
$ jq .terraform.backend cdktf.out/stacks/hello/cdk.tf.json
{
  "local": {
    "path": "/home/alice/hello/terraform.hello.tfstate"
  }
}
```

`--local` を付けずに、端末で `cdktn init` を実行すると、`Do you want to continue with Terraform Cloud remote state management?` と聞かれる。`Y` を選ぶと、ブラウザーを開いて HCP Terraform（旧 Terraform Cloud）にログインし、organization と workspace を選ぶ。そのときの `main.ts` には、`cdktn` の `CloudBackend` を使う次のようなコードが加わる。本書では HCP Terraform のアカウントを使わないので、この手順は動かしていない。ここまでの動作と、次のコードは、`cdktn` のソースを読んで確かめたものである。

```ts
const stack = new MyStack(app, "hello");
new CloudBackend(stack, {
  hostname: "app.terraform.io",
  organization: "acme",
  workspaces: new NamedCloudWorkspace("hello"),
});
```

ローカルに置いた状態は、そのファイルを持つ一台のマシンからしか更新できない。チームで共有するときは、`main.ts` にバックエンドを書き足して、`terraform` ブロックの `backend` を差し替える。書き方は[「バックエンドと状態の共有」](../code/backends.md)で説明する。

## `--target`: プロジェクトが動かす CLI を決める

`--target` は、プロジェクトが Terraform と OpenTofu のどちらで動くかを決める。値は `terraform`、`opentofu`、`both` で、`cdktf.json` の `targetVersions` に書かれる。

```console
$ cd ~
$ for t in terraform opentofu both; do mkdir -p tg-$t; (cd tg-$t && cdktn init --template=typescript --local --project-name=tg --project-description=x --target=$t --enable-crash-reporting=false --enable-usage-telemetry=false --providers local --from-terraform-project=no > /dev/null 2>&1; echo "== $t"; jq -c .targetVersions cdktf.json); done
== terraform
{"terraform":">=1.5.7"}
== opentofu
{"opentofu":">=1.6.0"}
== both
{"terraform":">=1.5.7","opentofu":">=1.6.0"}
```

`targetVersions` の値は npm の semver の範囲で書かれる。`cdktn` はこの範囲から、設定の `required_version` を作る。`terraform` を選ぶと Terraform 1.5.7 以降、`opentofu` を選ぶと OpenTofu 1.6.0 以降が対象になる。`both` は両方を対象にする。

`targetVersions` は、もう一つの役割を持つ。`cdktn` がどのコマンドを呼ぶかを決める手がかりになる。次の順に決まる。

1. `--binary` オプション
2. 環境変数 `TERRAFORM_BINARY_NAME`
3. `targetVersions` に OpenTofu だけが書かれているときは `tofu`
4. それ以外は `terraform`

![`--binary`、環境変数、`targetVersions` の順に調べ、先に当てはまったもので呼ぶコマンドが決まる](../images/binary-order.svg)

`hello` は `--target=opentofu` で作ったので、`cdktn` は `tofu` を呼ぶ。`cdktn debug` が表示する `terraform:` の行は呼ばれるコマンドのバージョンである。

```console
$ cd ~/hello
$ cdktn debug
terraform: 1.13.10
$ cdktn --binary terraform debug
terraform: 1.17.2
```

`cdktn debug` の表示では、OpenTofu の場合も `terraform:` というラベルが使われる。決まり方の詳細と、あとから切り替える手順は[「OpenTofu と Terraform を切り替える」](../recipes/engines.md)で説明する。
