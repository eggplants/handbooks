# スタックとコンストラクト

`cdktn` のアプリケーションはコンストラクトの木としてできている。根に `App` があり、その下に `TerraformStack` が並び、スタックの下に、プロバイダー、リソース、変数、出力といった Terraform の要素が置かれる。要素の一つ一つが、`constructs` ライブラリの `Construct` を継承したクラスのインスタンスである。

![`App` の下にスタックがあり、スタックの下にコンストラクトが並ぶ。各コンストラクトの位置が、パスと論理 ID になる](../images/construct-tree.svg)

スタックは、反映の単位でもある。スタックごとに、Terraform の作業ディレクトリ、状態、バックエンドができる。コンストラクトは、リソースをいくつか組み合わせた部品で、自作のクラスにもなる。

## 木のパスと自作のコンストラクト

次のアプリケーションは `File` を二つ組み合わせた自作のコンストラクト `ConfigFile` を作り、スタックの下に二つ置く。

```ts
import { Construct } from "constructs";
import { App, TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

interface ConfigFileProps {
  readonly name: string;
}

class ConfigFile extends Construct {
  public readonly file: File;

  constructor(scope: Construct, id: string, props: ConfigFileProps) {
    super(scope, id);
    this.file = new File(this, "file", {
      filename: `${props.name}.conf`,
      content: `name=${props.name}\n`,
    });
  }
}

class AppStack extends TerraformStack {
  constructor(scope: Construct, id: string) {
    super(scope, id);
    new LocalProvider(this, "local");
    new File(this, "top", { filename: "top.txt", content: "top\n" });
    new ConfigFile(this, "dev", { name: "dev" });
    new ConfigFile(this, "prod", { name: "prod" });
  }
}

const app = new App();
new AppStack(app, "lib");
app.synth();
```

コンストラクターの引数はどのクラスも `(scope, id, 設定)` の順である。`scope` は、自分を含む親のコンストラクトで、`this` を渡す。`id` は、親の下で一意な名前である。親から子へと `id` をたどった文字列が、コンストラクトのパス（`node.path`）になる。`ConfigFile` の中の `File` のパスは `lib/dev/file` と `lib/prod/file` である。

```console
$ cdktn synth

Generated Terraform code for the stacks: lib
$ jq '.resource.local_file | keys' cdktf.out/stacks/lib/cdk.tf.json
[
  "dev_file_0EE060D1",
  "prod_file_A9F1BAF0",
  "top"
]
```

## 論理 ID はパスから決まる

合成のとき、Terraform のリソースの名前（論理 ID）は、パスから作られる。スタックの直下に置いたコンストラクトは、`id` がそのまま論理 ID になる（`top`）。深く置いたコンストラクトは、スタックより下のパスをつなげた名前に、パス全体から作ったハッシュが付く（`prod_file_A9F1BAF0`）。ハッシュはパス全体から作られるので、パスをつなげた名前だけでは区別できない別の位置のコンストラクトも、別の論理 ID になる。

論理 ID は Terraform の状態の中でリソースを識別する名前である。コンストラクトの `id` を変えたり、置き場所を移したりすると、論理 ID が変わり、Terraform は古いリソースを削除して新しいリソースを作ると判断する。`overrideLogicalId` で、論理 ID を固定できる。

```ts
import { App, TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

const app = new App();
const stack = new TerraformStack(app, "override");
new LocalProvider(stack, "local");
const file = new File(stack, "file", { filename: "a.txt", content: "a" });
file.overrideLogicalId("conf");
app.synth();
```

```console
$ cdktn synth --app "npx tsx override.ts" --output override.out
Generated Terraform code for the stacks: override
$ jq '.resource.local_file | keys' override.out/stacks/override/cdk.tf.json
[
  "conf"
]
```

## `id` の制約

同じ親の下に、同じ `id` のコンストラクトを置くと、エラーになる。

```ts
import { App, TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

const app = new App();
const stack = new TerraformStack(app, "dup");
new LocalProvider(stack, "local");
new File(stack, "a", { filename: "a.txt", content: "1" });
new File(stack, "a", { filename: "b.txt", content: "2" });
app.synth();
```

```console
$ cdktn synth --app "npx tsx dup.ts" --output dup.out
Error: There is already a Construct with name 'a' in TerraformStack [dup]
```

スタックの `id` は空白や、`*`、`?`、`[`、`]`、`{`、`}`、`!` を含められない。`cdktn deploy "*"` のように、スタックの名前をパターンとして指定するときに、`*` などがパターンと区別できなくなるからである。

## スタックの外には置けない

`cdktf.json` の `failOnConstructsOutsideOfStacks` が `true` のプロジェクトでは、`App` の直下にスタック以外のコンストラクトを置くと、合成でエラーになる。`TerraformVariable` を `app` の下に作ってみる。

```ts
import { App, TerraformVariable } from "cdktn";

const app = new App();
new TerraformVariable(app, "orphan", { type: "string" });
app.synth();
```

```console
$ cdktn synth --app "npx tsx outside.ts" --output outside.out
Error: Found constructs outside of a TerraformStack (did you pass scope=app instead of scope=stack?):
  - orphan
```

## スタックの依存を明示する

スタックの間に参照があれば、依存は自動で記録される（[「`cdktn synth`: Terraform の設定を出力する」](../synth/synth.md)）。参照がなくても、反映の順番を決めたいときは、`addDependency` で明示する。

```ts
import { App, TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

const app = new App();
const first = new TerraformStack(app, "first");
new LocalProvider(first, "local");
new File(first, "f", { filename: "first.txt", content: "1" });
const second = new TerraformStack(app, "second");
new LocalProvider(second, "local");
new File(second, "f", { filename: "second.txt", content: "2" });
second.addDependency(first);
app.synth();
```

```console
$ cdktn synth --app "npx tsx dep.ts" --output dep.out
Generated Terraform code for the stacks: first, second
$ jq '.stacks | map_values(.dependencies)' dep.out/manifest.json
{
  "first": [],
  "second": [
    "first"
  ]
}
```
