# OpenTofu と Terraform を切り替える

`cdktn` は、Terraform と OpenTofu のどちらでも動く。切り替えたいとき、または両方で動くコードを書きたいときに、確かめる箇所は三つある。呼び出されるコマンド、設定に書かれるバージョンの制約、使える関数である。加えて、バイナリのバージョンを実行前に検査する設定もある。

```ts
import { Construct } from "constructs";
import { App, TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

class EnginesStack extends TerraformStack {
  constructor(scope: Construct, id: string) {
    super(scope, id);
    new LocalProvider(this, "local");
    new File(this, "greeting", {
      filename: "greeting.txt",
      content: "Hello from the engine\n",
    });
  }
}

const app = new App();
new EnginesStack(app, "engines");
app.synth();
```

## 呼び出されるコマンド

`--target=both` で作ったので、`cdktf.json` の `targetVersions` には Terraform と OpenTofu の両方が書かれている。このとき、`cdktn` は `terraform` を呼ぶ。`--binary` か、環境変数 `TERRAFORM_BINARY_NAME` で、コマンドを指定する。

```console
$ jq -c .targetVersions cdktf.json
{"terraform":">=1.5.7","opentofu":">=1.6.0"}
$ cdktn diff
engines  Terraform used the selected providers to generate the following execution
$ cdktn diff --binary tofu
engines  OpenTofu used the selected providers to generate the following execution
$ TERRAFORM_BINARY_NAME=tofu cdktn diff
engines  OpenTofu used the selected providers to generate the following execution
```

`--binary` と `TERRAFORM_BINARY_NAME` が `targetVersions` よりも優先される。常に OpenTofu で動かすプロジェクトでは、`targetVersions` を OpenTofu だけにしておくと、オプションも環境変数も要らない。

## 設定に書かれるバージョンの制約

`targetVersions` は、合成した設定の `required_version` になる。Terraform は `settings.tf.json` を、OpenTofu は `settings.tofu.json` を読む。

```console
$ cdktn synth
Generated Terraform code for the stacks: engines
$ jq -c . cdktf.out/stacks/engines/settings.tf.json cdktf.out/stacks/engines/settings.tofu.json
{"terraform":{"required_version":">= 1.5.7"}}
{"terraform":{"required_version":">= 1.6.0"}}
```

OpenTofu 1.8 以降は `.tofu` の拡張子を持つファイルを、同じ名前の `.tf` のファイルの代わりに読む。OpenTofu 1.12 以降は `required_version` を、`.tofu` のファイルからだけ読む。そのため、`cdktn` は、Terraform 用と OpenTofu 用の二つのファイルを書き、それぞれが自分の制約だけを持つようにしている。

## 使える関数は対象のバージョンで決まる

`Fn` の関数には、特定のバージョンから使えるものがあり、`cdktn` は、`targetVersions` と照らして、合成のときに検査する（[「関数と演算子」](../code/functions.md)）。

```ts
import { App, Fn, TerraformOutput, TerraformStack } from "cdktn";

const app = new App();
const stack = new TerraformStack(app, "ephemeral");
new TerraformOutput(stack, "check", { value: Fn.ephemeralasnull("x") });
app.synth();
```

```console
$ cdktn synth --app "npx tsx ephemeral.ts" --output ephemeral.out
  [ephemeral] Terraform function "ephemeralasnull" requires terraform >=1.10.0, but the project targets terraform >=1.5.7. It is available in terraform >=1.10.0 and opentofu >=1.11.0.
  [ephemeral] Terraform function "ephemeralasnull" requires opentofu >=1.11.0, but the project targets opentofu >=1.6.0. It is available in terraform >=1.10.0 and opentofu >=1.11.0.
```

`ephemeralasnull` は、Terraform 1.10 以降と OpenTofu 1.11 以降で使える。`both` のプロジェクトは、どちらの対象の最低バージョンもこの関数の要件を満たさないので、Terraform と OpenTofu のそれぞれについてエラーが出た。対象を Terraform 1.10 以降だけにすれば、合成が通る。

```console
$ jq '.targetVersions = {"terraform": ">=1.10.0"}' cdktf.json > cdktf.json.new && mv cdktf.json.new cdktf.json
$ cdktn synth --app "npx tsx ephemeral.ts" --output ephemeral.out
Generated Terraform code for the stacks: ephemeral
```

## バイナリの検査を有効にする

`cdktf.json` の `validateInstalledBinary` を `true` にすると、`cdktn diff`、`deploy`、`destroy` は、インストールされているコマンドが `targetVersions` の範囲か、実行の前に確かめる（[「`cdktf.json`: プロジェクトの設定ファイル」](../project/config.md)）。切り替えを間違えて、対象外のバージョンで反映してしまうことを防げる。
