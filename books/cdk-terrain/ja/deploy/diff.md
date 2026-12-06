# `cdktn diff`: 変更を確かめる

`cdktn diff` は、Terraform の `plan` にあたる。反映の前に、何が作られ、変わり、消えるのかを確かめるときに使う。ここでは `~/multi` の二つのスタックに、変数と出力を足して使う。

```ts
import { Construct } from "constructs";
import { App, TerraformOutput, TerraformStack, TerraformVariable } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

class BaseStack extends TerraformStack {
  public readonly config: File;

  constructor(scope: Construct, id: string) {
    super(scope, id);
    new LocalProvider(this, "local");

    const region = new TerraformVariable(this, "region", {
      type: "string",
      default: "ap-northeast-1",
    });
    this.config = new File(this, "base-conf", {
      filename: "base.conf",
      content: `region=${region.stringValue}\n`,
    });
    new TerraformOutput(this, "config_path", { value: this.config.filename });
    new TerraformOutput(this, "region_value", {
      value: region.stringValue,
      sensitive: true,
    });
  }
}

class AppStack extends TerraformStack {
  constructor(scope: Construct, id: string, base: BaseStack) {
    super(scope, id);
    new LocalProvider(this, "local");

    const file = new File(this, "app-conf", {
      filename: "app.conf",
      content: `base=${base.config.filename}\n`,
    });
    new TerraformOutput(this, "app_config", { value: file.filename });
  }
}

const app = new App();
const base = new BaseStack(app, "base");
new AppStack(app, "app", base);
app.synth();
```

スタックの名前を渡さずに実行すると、スタックが複数あるので、どれを対象にするかを聞き返される。

```console
$ cdktn diff

Usage Error: Found more than one stack, please specify a target stack. Run cdktn diff <stack> with one of these stacks: app, base
```

スタックの名前を渡す。

```console
$ cdktn diff base
Plan: 1 to add, 0 to change, 0 to destroy.

Changes to Outputs:
  + config_path                                    = "base.conf"
  + cross-stack-output-local_filebase-conffilename = (sensitive value)
  + region_value                                   = (sensitive value)

─────────────────────────────────────────────────────────────────────────────
```

`base` にあるリソース一つが作られる計画である。`Changes to Outputs` は、出力値が変わることを示している。`sensitive` の出力は `(sensitive value)` と、値を伏せて表示される。

## `--skip-synth`: 合成を省く

`cdktn diff` は、実行のたびに合成からやり直す。すでに `cdktf.out/` に最新の設定がある、と分かっているときは、`--skip-synth` で省ける。先に `base` を反映して、状態をそろえる。

```console
$ cdktn deploy base --auto-approve
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
```

`main.ts` で `region` の既定値を書き換える。`--skip-synth` を付けた `cdktn diff` は `main.ts` を読み直さず、前回の合成の結果を使うので、変更に気づかない。

```console
$ sed -i 's/ap-northeast-1/us-east-1/' main.ts
$ cdktn diff base --skip-synth
base  No changes. Your infrastructure matches the configuration.
$ cdktn diff base
Plan: 1 to add, 0 to change, 1 to destroy.
```

`--skip-synth` は、合成の結果をそのまま使うので、`main.ts` を書き換えたあとは付けない。付けてよいのは同じ合成を何度も使うときだけである。例えば、CI で `cdktn synth` を一度実行して、続けて複数のスタックの `diff` を実行するときである。

## `--refresh-only`: Terraform の外での変更を確かめる

`--refresh-only` を付けると、コードの変更は無視して、管理しているリソースが Terraform の外で変わっていないかだけを確かめる。`base.conf` を、`cdktn` を通さずに消してみる。

```console
$ rm cdktf.out/stacks/base/base.conf
$ cdktn diff base --refresh-only
base  Note: Objects have changed outside of OpenTofu

OpenTofu detected the following changes made outside of OpenTofu since the
last "tofu apply" which may have affected this plan:
base    # local_file.base-conf (base-conf) has been deleted
```

`Objects have changed outside of OpenTofu` は、状態の記録と実際のリソースに食い違いがあるという通知である。この計画は食い違いを状態に記録するだけで、リソースを作り直さない。

## オプション

| オプション | 内容 |
|---|---|
| `-a`、`--app`、`-o`、`--output` | `cdktn synth` と同じ（[「`cdktn synth`: Terraform の設定を出力する」](../synth/synth.md)） |
| `--skip-synth` | 合成を省いて、`cdktf.out/` の既存の設定を使う |
| `--refresh-only` | コードの変更ではなく、Terraform の外で加えられた変更だけを確かめる |
| `--var`、`--var-file` | 変数の値を渡す（[「`--var` / `--var-file`: 変数を渡す」](variables.md)） |
| `--terraform-parallelism` | `-parallelism` として、Terraform に並列度を渡す。HCP Terraform のバックエンドでは使えない |
| `--migrate-state` | バックエンドを切り替えたあとで、状態の移行を承認する |
| `--skip-provider-lock` | `cdktn` が実行するプロバイダーのロックの更新（`providers lock`）を止める。HCP Terraform では問題が出ることがある |
| `--no-color` | 色や装飾を付けない |

`cdktn diff` には `plan` という別名もある。
