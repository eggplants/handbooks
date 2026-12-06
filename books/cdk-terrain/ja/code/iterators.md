# 繰り返しと条件

繰り返しと条件は、何で繰り返すかによって、使う道具が変わる。合成の時点で分かっている値なら、TypeScript の `forEach` や `if` で書く。反映のときまで決まらない値（ほかのリソースの属性など）なら、`TerraformIterator`、`TerraformCount`、`conditional` を使う。この三つは、それぞれ Terraform の `for_each`、`count`、条件式に変換される。

## TypeScript の繰り返しと条件

`dev`、`staging`、`prod` の三つの環境の設定ファイルを作るときは、`forEach` が使える。配列はアプリケーションの中の値だからである。`cdktn` に渡るときには、三つのリソースが並んだ、繰り返しのない設定になっている（[「`cdktn` とはなにか」](../intro/what-is-cdktn.md)）。条件も同じで、`if` で書いた分岐は合成の時点で決まる。

```ts
import { App, TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

const app = new App();
const stack = new TerraformStack(app, "cond");
new LocalProvider(stack, "local");

new File(stack, "common", { filename: "common.txt", content: "common\n" });
if (process.env.ENV === "prod") {
  new File(stack, "prod_only", { filename: "prod.txt", content: "prod\n" });
}
app.synth();
```

```console
$ cdktn synth --app "npx tsx cond.ts" --output cond.out
Generated Terraform code for the stacks: cond
$ jq '.resource.local_file | keys' cond.out/stacks/cond/cdk.tf.json
[
  "common"
]
$ ENV=prod cdktn synth --app "npx tsx cond.ts" --output cond-prod.out
Generated Terraform code for the stacks: cond
$ jq '.resource.local_file | keys' cond-prod.out/stacks/cond/cdk.tf.json
[
  "common",
  "prod_only"
]
```

環境変数 `ENV` が `prod` のときだけ、`prod_only` のリソースが合成される。設定を JSON ファイルから読む、リストの長さでリソースの数を決める、といったことも、普通の TypeScript で書ける。

## `TerraformIterator`: `for_each` に変換する

リソースの属性や変数のように、合成の時点で値が決まらないものの数だけ、リソースを作るときは、Terraform の `for_each` に変換される `TerraformIterator` を使う。リソースの `forEach` に渡し、イテレーターの `value` と `key` を、設定の値に使う。

```ts
import { App, TerraformIterator, TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

const app = new App();
const stack = new TerraformStack(app, "iter");
new LocalProvider(stack, "local");

const envs = TerraformIterator.fromList(["dev", "staging", "prod"]);
new File(stack, "conf", {
  forEach: envs,
  filename: `${envs.value}.conf`,
  content: `env=${envs.value}\n`,
});

const replicas = TerraformIterator.fromMap({ dev: 1, staging: 1, prod: 3 });
new File(stack, "replicas", {
  forEach: replicas,
  filename: `${replicas.key}.replicas`,
  content: `replicas=${replicas.value}\n`,
});
app.synth();
```

```console
$ cdktn synth --app "npx tsx iter.ts" --output iter.out
Generated Terraform code for the stacks: iter
$ jq '.resource.local_file | map_values({for_each, filename})' iter.out/stacks/iter/cdk.tf.json
{
  "conf": {
    "for_each": "${toset([\"dev\", \"staging\", \"prod\"])}",
    "filename": "${each.value}.conf"
  },
  "replicas": {
    "for_each": {
      "dev": 1,
      "prod": 3,
      "staging": 1
    },
    "filename": "${each.key}.replicas"
  }
}
```

`fromList` はリストから、`fromMap` はマップから作る。`fromList` で作ったイテレーターでは `value` が各要素を表し、`fromMap` で作ったものでは `key` が各エントリのキー、`value` が値を表す。どれも `${each.value}` のような Terraform の式になって、設定に入る。要素がオブジェクトのときは、`iterator.getString("name")` のように、属性を名前で読む。

リソースが `for_each` で複数できたあと、それぞれのアドレスには、キーが入る。

```console
$ cdktn deploy iter --app "npx tsx iter.ts" --output iter.out --auto-approve
iter  local_file.replicas["prod"]: Creating...
local_file.replicas["staging"]: Creating...
iter  local_file.replicas["dev"]: Creating...
iter  local_file.conf["dev"]: Creating...
iter  local_file.conf["staging"]: Creating...
local_file.conf["prod"]: Creating...
Apply complete! Resources: 6 added, 0 changed, 0 destroyed.
```

## `TerraformCount`: `count` に変換する

`count` は、同じ設定のリソースを決まった数だけ作る。`count.index` は数値のトークンなので、文字列に埋め込むときは `Token.asString` を通す（[「関数と演算子」](functions.md)）。

```ts
const count = TerraformCount.of(2);
new File(stack, "numbered", {
  count,
  filename: `n-${Token.asString(count.index)}.txt`,
  content: "x",
});
```

## `precondition` で検査する

合成の時点では決まらない値が、期待の範囲にあるかは `lifecycle` の `precondition` で検査できる。条件を満たさないと、エラーになる。`plan` の時点で値が分かれば `plan` で、`apply` まで決まらない値なら `apply` で失敗する。

```ts
import {
  App,
  Op,
  TerraformStack,
  TerraformVariable,
  VariableType,
} from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

const app = new App();
const stack = new TerraformStack(app, "guard");
new LocalProvider(stack, "local");

const replicas = new TerraformVariable(stack, "replicas", {
  type: VariableType.NUMBER,
  default: 5,
});
new File(stack, "guarded", {
  filename: "guarded.txt",
  content: "x",
  lifecycle: {
    precondition: [
      {
        condition: Op.lte(replicas.numberValue, 3),
        errorMessage: "replicas は 3 以下にする",
      },
    ],
  },
});
app.synth();
```

```console
$ cdktn diff guard --app "npx tsx guard.ts" --output guard.out
│ Error: Resource precondition failed
│
│   on cdk.tf.json line 29, in resource.local_file.guarded.lifecycle.precondition[0]:
│   29:               "condition": "${(var.replicas <= 3)}",
│     ├────────────────
│     │ var.replicas is 5
│
│ replicas は 3 以下にする
$ cdktn diff guard --app "npx tsx guard.ts" --output guard.out --var replicas=2
Plan: 1 to add, 0 to change, 0 to destroy.
```

`postcondition` は、リソースが作られたあとの値を検査する。変数の値を検査するには、`TerraformVariable` の `addValidation` も使える（[「変数、出力、ローカル値」](variables.md)）。
