# `--hcl`: HCL で出力する

`cdktn synth` は、既定では JSON の `cdk.tf.json` を書き出す。`--hcl` を付けると、Terraform の設定を HCL の `cdk.tf` で書き出す。JSON よりも読みやすいので、生成された設定をレビューしたり、HCL のまま別のツールに渡したりするときに使う。

```console
$ cd ~/multi
$ cdktn synth --hcl --output cdktf-hcl.out

Generated Terraform code for the stacks: app, base
$ ls cdktf-hcl.out/stacks/base
cdk.tf  metadata.json  settings.tf.json  settings.tofu.json
```

`cdk.tf.json` の代わりに `cdk.tf` ができた。`metadata.json` も同じディレクトリに加わる。`app` スタックの `cdk.tf` を見る。

```console
$ cat cdktf-hcl.out/stacks/app/cdk.tf
terraform {
  required_providers {
    local = {
      version = "2.9.1"
      source  = "hashicorp/local"
    }
  }
  backend "local" {
    path = "/home/alice/multi/terraform.app.tfstate"
  }


}

provider "local" {
}
resource "local_file" "app-conf" {
  content  = <<EOF
base=${data.terraform_remote_state.cross-stack-reference-input-base.outputs.cross-stack-output-local_filebase-conffilename}

EOF
  filename = "app.conf"
}
data "terraform_remote_state" "cross-stack-reference-input-base" {
  backend   = "local"
  workspace = "${terraform.workspace}"
  config = {
    path = "/home/alice/multi/terraform.base.tfstate"
  }
}
```

JSON と同じ内容が `terraform`、`provider`、`resource`、`data` のブロックとして書かれている。スタック間の参照で作られた `data "terraform_remote_state"` もそのまま入っている。

## 環境変数 `SYNTH_HCL_OUTPUT` で切り替える

`cdktn diff` や `cdktn deploy` には `--hcl` がない。これらを HCL の出力で動かすには、環境変数 `SYNTH_HCL_OUTPUT` を `true` か `1` にして `cdktn` を実行する。`cdktn synth --hcl` も、アプリケーションにこの環境変数を渡して HCL の出力を有効にしている。

```console
$ SYNTH_HCL_OUTPUT=true cdktn diff base --output hcl-diff.out
Plan: 1 to add, 0 to change, 0 to destroy.
```

**`App` に `hclOutput: true` を渡しても、`cdktn` から実行したときは HCL にならない。** `cdktn` が、アプリケーションを実行するときに `SYNTH_HCL_OUTPUT` を必ず設定するからである。値は、`--hcl` か環境変数で HCL が選ばれていれば `true`、選ばれていなければ `false` になる。アプリケーションの側では、この環境変数が設定よりも優先される。

```ts
import { App, TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

const app = new App({ hclOutput: true });
const stack = new TerraformStack(app, "hclapp");
new LocalProvider(stack, "local");
new File(stack, "f", { filename: "f.txt", content: "x" });
app.synth();
```

```console
$ cdktn synth --app "npx tsx hclapp.ts" --output hclapp.out

Generated Terraform code for the stacks: hclapp
$ ls hclapp.out/stacks/hclapp
cdk.tf.json  settings.tf.json  settings.tofu.json
$ SYNTH_HCL_OUTPUT=1 cdktn synth --app "npx tsx hclapp.ts" --output hclapp2.out

Generated Terraform code for the stacks: hclapp
$ ls hclapp2.out/stacks/hclapp
cdk.tf  metadata.json  settings.tf.json  settings.tofu.json
```

`hclOutput: true` を渡したのに、1 回目は `cdk.tf.json` ができた。環境変数を付けた 2 回目は `cdk.tf` ができている。`App` の設定が反映されるのは、`cdktn` を通さずに `npx tsx main.ts` のようにアプリケーションを直接実行するときと、単体テストで合成するときである。

## 同じ出力先に JSON と HCL を混ぜない

出力先のディレクトリに、前の合成で書いた `cdk.tf.json` が残っていると、`--hcl` で書いた `cdk.tf` と両方が Terraform に読まれる。同じリソースや出力が二重に定義されて、`cdktn diff` が失敗する。

```console
$ cdktn synth --hcl

Generated Terraform code for the stacks: app, base
$ cdktn diff base
│ Error: Duplicate output definition
│
│   on cdk.tf.json line 15, in output:
│   15:     "cross-stack-output-local_filebase-conffilename": {
│
│ An output named "cross-stack-output-local_filebase-conffilename" was
│ already defined at cdk.tf:25,1-56. Output names must be unique within a
│ Error: Duplicate output definition
│
│   on cdk.tf.json line 15, in output:
│   15:     "cross-stack-output-local_filebase-conffilename": {
│
│ An output named "cross-stack-output-local_filebase-conffilename" was
│ already defined at cdk.tf:25,1-56. Output names must be unique within a
│ Error: Duplicate output definition
│
│   on cdk.tf.json line 15, in output:
│   15:     "cross-stack-output-local_filebase-conffilename": {
│
│ An output named "cross-stack-output-local_filebase-conffilename" was
│ already defined at cdk.tf:25,1-56. Output names must be unique within a
│ Error: Duplicate output definition
│
│   on cdk.tf.json line 15, in output:
│   15:     "cross-stack-output-local_filebase-conffilename": {
│
│ An output named "cross-stack-output-local_filebase-conffilename" was
│ already defined at cdk.tf:25,1-56. Output names must be unique within a
│ Error: Duplicate output definition
│
│   on cdk.tf.json line 15, in output:
│   15:     "cross-stack-output-local_filebase-conffilename": {
│
│ An output named "cross-stack-output-local_filebase-conffilename" was
│ already defined at cdk.tf:25,1-56. Output names must be unique within a
```

形式を切り替えるときは、出力先を分けるか、古い方のファイルを削除する。

```console
$ rm cdktf.out/stacks/base/cdk.tf cdktf.out/stacks/app/cdk.tf
```
