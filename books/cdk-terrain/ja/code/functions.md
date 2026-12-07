# 関数と演算子

リソースの属性や変数は、アプリケーションを実行する時点では値が決まらないトークンである（[「リソースとデータソース」](resources.md)）。トークンを使った計算を TypeScript の演算子で書いても、Terraform の式にはならない。Terraform の関数と演算子は、`Fn` と `Op` のメソッドとして用意されている。

```ts
import {
  App,
  Fn,
  Op,
  TerraformLocal,
  TerraformOutput,
  TerraformStack,
  TerraformVariable,
  VariableType,
  conditional,
} from "cdktn";

const app = new App();
const stack = new TerraformStack(app, "fn");
const env = new TerraformVariable(stack, "env", {
  type: VariableType.STRING,
  default: "dev",
});
const names = new TerraformLocal(stack, "names", Fn.split(",", "a,b,c"));

new TerraformOutput(stack, "upper", { value: Fn.upper(env.stringValue) });
new TerraformOutput(stack, "joined", {
  value: Fn.join("-", [env.stringValue, "app"]),
});
new TerraformOutput(stack, "replicas", {
  value: conditional(Op.eq(env.stringValue, "prod"), 3, 1),
});
new TerraformOutput(stack, "second", { value: Fn.element(names.asList, 1) });
new TerraformOutput(stack, "plus", { value: Op.add(1, 2) });
app.synth();
```

```console
$ cdktn synth --app "npx tsx fn.ts" --output fn.out
Generated Terraform code for the stacks: fn
$ jq '.output | map_values(.value)' fn.out/stacks/fn/cdk.tf.json
{
  "joined": "${join(\"-\", [var.env, \"app\"])}",
  "plus": "${(1 + 2)}",
  "replicas": "${(var.env == \"prod\") ? 3 : 1}",
  "second": "${element(local.names, 1)}",
  "upper": "${upper(var.env)}"
}
```

`Fn` のメソッドは Terraform の組み込み関数と同じ名前で、引数と戻り値に型が付いている（`Fn.upper`、`Fn.join`、`Fn.element` など）。`Op` は、`add`、`sub`、`mul`、`div`、`mod`、`negate` の算術と、`eq`、`neq`、`lt`、`lte`、`gt`、`gte` の比較、`and`、`or`、`not` の論理を持つ。条件式 `条件 ? 真の値 : 偽の値` は `conditional` で書く。

## 数値のトークンを文字列に埋め込む

数値のトークンを、テンプレート文字列にそのまま埋め込むと、意図しない値になる。`count.index` は数値のトークンで、次のように書いた `filename` は Terraform の式にならずに、数値を符号化した文字列になる。

```ts
import { App, TerraformCount, TerraformStack, Token } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

const app = new App();
const stack = new TerraformStack(app, "count");
new LocalProvider(stack, "local");

const count = TerraformCount.of(2);
new File(stack, "wrong", {
  count,
  filename: `wrong-${count.index}.txt`,
  content: "x",
});
new File(stack, "right", {
  count,
  filename: `right-${Token.asString(count.index)}.txt`,
  content: "x",
});
app.synth();
```

```console
$ cdktn synth --app "npx tsx count.ts" --output count.out
Generated Terraform code for the stacks: count
$ jq '.resource.local_file | map_values(.filename)' count.out/stacks/count/cdk.tf.json
{
  "right": "right-${count.index}.txt",
  "wrong": "wrong--8.109562212591379e+298.txt"
}
```

`wrong` の `filename` は `wrong--8.1095e+298.txt` のように、桁外れの数値を含む（小数部の桁の値は、実行のたびに変わる）。数値のトークンは型を合わせるために、実際には特別な数値として表されていて、文字列に埋め込むと、その数値がそのまま出てしまう。`Token.asString` で文字列のトークンにすれば、`right` のように、Terraform の式（`${count.index}`）になる。

## 関数が対象のバージョンで使えるか

`Fn` の関数には、Terraform や OpenTofu の特定のバージョンから使えるものがある。`cdktn` は、`cdktf.json` の `targetVersions` と照らして、使えない関数を合成の検証で見つける。

```ts
import { App, Fn, TerraformOutput, TerraformStack } from "cdktn";

const app = new App();
const stack = new TerraformStack(app, "ephemeral");
new TerraformOutput(stack, "check", { value: Fn.ephemeralasnull("x") });
app.synth();
```

```console
$ cdktn synth --app "npx tsx ephemeral.ts" --output ephemeral.out
  [ephemeral] Terraform function "ephemeralasnull" requires opentofu >=1.11.0, but the project targets opentofu >=1.6.0. It is available in terraform >=1.10.0 and opentofu >=1.11.0.
```

エラーは、`ephemeralasnull` が OpenTofu 1.11.0 以降でしか使えないのに、プロジェクトは OpenTofu 1.6.0 以降を対象にしている、と伝えている。`targetVersions` を新しいバージョンに上げるか、その関数を使わないようにする。
