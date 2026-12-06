# `cdktn synth`: Terraform の設定を出力する

スタックが複数あるアプリケーションを例に、`cdktn synth` が何を書き出すかを見る。`base` スタックが設定ファイルを一つ作り、`app` スタックがそのファイル名を自分の設定ファイルに書き込む。

```ts
import { Construct } from "constructs";
import { App, TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

class BaseStack extends TerraformStack {
  public readonly config: File;

  constructor(scope: Construct, id: string) {
    super(scope, id);
    new LocalProvider(this, "local");
    this.config = new File(this, "base-conf", {
      filename: "base.conf",
      content: "region=ap-northeast-1\n",
    });
  }
}

class AppStack extends TerraformStack {
  constructor(scope: Construct, id: string, base: BaseStack) {
    super(scope, id);
    new LocalProvider(this, "local");
    new File(this, "app-conf", {
      filename: "app.conf",
      content: `base=${base.config.filename}\n`,
    });
  }
}

const app = new App();
const base = new BaseStack(app, "base");
new AppStack(app, "app", base);
app.synth();
```

```console
$ cd ~/multi
$ cdktn synth

Generated Terraform code for the stacks: app, base
```

`Generated Terraform code for the stacks:` に、合成されたスタックの名前が並ぶ。`cdktf.out/` の下を見る。

```console
$ ls cdktf.out cdktf.out/stacks
cdktf.out:
manifest.json  stacks

cdktf.out/stacks:
app  base
$ cat cdktf.out/manifest.json
{
  "stacks": {
    "app": {
      "annotations": [],
      "constructPath": "app",
      "dependencies": [
        "base"
      ],
      "name": "app",
      "stackMetadataPath": "stacks/app/metadata.json",
      "synthesizedStackPath": "stacks/app/cdk.tf.json",
      "workingDirectory": "stacks/app"
    },
    "base": {
      "annotations": [],
      "constructPath": "base",
      "dependencies": [],
      "name": "base",
      "stackMetadataPath": "stacks/base/metadata.json",
      "synthesizedStackPath": "stacks/base/cdk.tf.json",
      "workingDirectory": "stacks/base"
    }
  },
  "version": "0.25.1"
}
```

`manifest.json` の `dependencies` で、`app` が `base` に依存していることが分かる。`AppStack` が `base.config.filename` を使ったので、`cdktn` が依存を自動で記録した。`cdktn deploy` は、この依存の順にスタックを反映する。

依存が二つのスタックの設定にどう書かれるかを、`cdk.tf.json` で確かめる。`base` には、ファイル名を出力する `output` が、`app` には、その出力を読む `terraform_remote_state` が加わっている。

```console
$ jq .output cdktf.out/stacks/base/cdk.tf.json
{
  "cross-stack-output-local_filebase-conffilename": {
    "sensitive": true,
    "value": "${local_file.base-conf.filename}"
  }
}
$ jq .data cdktf.out/stacks/app/cdk.tf.json
{
  "terraform_remote_state": {
    "cross-stack-reference-input-base": {
      "backend": "local",
      "config": {
        "path": "/home/alice/multi/terraform.base.tfstate"
      },
      "workspace": "${terraform.workspace}"
    }
  }
}
```

別のスタックのリソースの属性を使うと、`cdktn` は、参照される側のスタックに出力値を足し、参照する側のスタックに、その出力を読む `terraform_remote_state` を足す。スタック間の出力は値の内容に関わらず `"sensitive": true` で書き出される。状態の置き場所（`config.path`）は、参照される側のスタックのバックエンドの設定から作られる。

## 合成が失敗するとき

`cdktn synth` は、`app.synth()` の中で設定を検証する。リソースに対応するプロバイダーのコンストラクトがスタックにないと、検証でエラーになる。次のアプリケーションは `LocalProvider` を作らずに `File` を作っている。

```ts
import { App, TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";

const app = new App();
const stack = new TerraformStack(app, "broken");
new File(stack, "orphan", { filename: "orphan.txt", content: "no provider\n" });
app.synth();
```

`--app` で、`cdktf.json` の `app` とは別のコマンドを指定できる。`--output` で、出力先も変える。

```console
$ cdktn synth --app "npx tsx broken.ts" --output cdktf-broken.out
Error: Validation failed with the following errors:
  [broken] Found resources without a matching provider construct. Please make sure to add provider constructs [e.g. new RandomProvider(...)] to your stack 'broken' for the following providers: local

If you wish to ignore these validations, pass 'skipValidation: true' to your App configuration.
```

検証そのものを省くには、`new App({ skipValidation: true })` とする。

## オプション

| オプション | 内容 |
|---|---|
| `-a`、`--app` | アプリケーションを実行するコマンド。既定は `cdktf.json` の `app` |
| `-o`、`--output` | 合成した設定の出力先。既定は `cdktf.json` の `output`、なければ `cdktf.out` |
| `--check-code-maker-output` | `.gen/` が生成済みかを確かめる。プロバイダーかモジュールが `cdktf.json` に書かれていれば、既定で確かめる |
| `--hcl` | HCL で出力する（[「`--hcl`: HCL で出力する」](hcl.md)） |
| `--show-performance-info` | 実行時間とメモリの使用量を表示する |

`cdktn synth` には `synthesize` という別名もある。
