# Functions and operators

The attributes of resources and variables are tokens whose values are not decided when the application runs ([Resources and data sources](resources.md)). Even if you write a calculation on tokens with TypeScript operators, it does not become a Terraform expression. Terraform's functions and operators are provided as methods of `Fn` and `Op`.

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

The methods of `Fn` have the same names as Terraform's built-in functions, and their arguments and return values are typed (`Fn.upper`, `Fn.join`, `Fn.element`, and so on). `Op` has the arithmetic operators `add`, `sub`, `mul`, `div`, `mod`, and `negate`, the comparisons `eq`, `neq`, `lt`, `lte`, `gt`, and `gte`, and the logical operators `and`, `or`, and `not`. You write the conditional expression `condition ? ifTrue : ifFalse` with `conditional`.

## Embedding a numeric token in a string

If you embed a numeric token directly in a template literal, you get an unintended value. `count.index` is a numeric token, and a `filename` written as follows does not become a Terraform expression. It becomes a string that encodes the number.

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

The `filename` of `wrong` contains an enormous number, as in `wrong--8.1095e+298.txt` (the digits of the fractional part change from run to run). To fit the type, a numeric token is actually represented as a special number, and when you embed it in a string, that number comes out as it is. If you turn it into a string token with `Token.asString`, it becomes a Terraform expression (`${count.index}`), as in `right`.

## Whether a function is usable in the target version

Some functions of `Fn` can be used only from a specific version of Terraform or OpenTofu. `cdktn` compares them with `targetVersions` in `cdktf.json` and finds the functions you cannot use during validation at synthesis.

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

The error says that `ephemeralasnull` can be used only in OpenTofu 1.11.0 and later, but the project targets OpenTofu 1.6.0 and later. Either raise `targetVersions` to a newer version or stop using that function.
