# Loops and conditions

The tool you use for a loop or a condition depends on what you loop over. If the value is known at synthesis time, write it with TypeScript's `forEach` and `if`. If the value is not decided until apply time (such as an attribute of another resource), use `TerraformIterator`, `TerraformCount`, and `conditional`. These three are converted to Terraform's `for_each`, `count`, and conditional expression, respectively.

## TypeScript loops and conditions

To create configuration files for the three environments `dev`, `staging`, and `prod`, you can use `forEach`, because the array is a value inside the application. By the time it reaches `cdktn`, it is configuration with three resources lined up and no loop ([What is `cdktn`](../intro/what-is-cdktn.md)). Conditions work the same way: a branch written with `if` is decided at synthesis time.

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

Only when the environment variable `ENV` is `prod` is the `prod_only` resource synthesized. Reading settings from a JSON file, or deciding the number of resources by the length of a list, can also be written in plain TypeScript.

## `TerraformIterator`: convert to `for_each`

When you create as many resources as there are items whose values are not decided at synthesis time, such as attributes of resources or variables, use `TerraformIterator`, which is converted to Terraform's `for_each`. Pass it to the resource's `forEach`, and use the iterator's `value` and `key` in the settings.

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

`fromList` creates one from a list, and `fromMap` creates one from a map. With an iterator made by `fromList`, `value` stands for each element. With one made by `fromMap`, `key` stands for the key of each entry and `value` stands for its value. All of them go into the configuration as Terraform expressions such as `${each.value}`. When the elements are objects, read an attribute by name, as in `iterator.getString("name")`.

After `for_each` creates several resources, the key is part of the address of each one.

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

## `TerraformCount`: convert to `count`

`count` creates a fixed number of resources with the same settings. `count.index` is a numeric token, so pass it through `Token.asString` when you embed it in a string ([Functions and operators](functions.md)).

```ts
const count = TerraformCount.of(2);
new File(stack, "numbered", {
  count,
  filename: `n-${Token.asString(count.index)}.txt`,
  content: "x",
});
```

## Check with `precondition`

You can check with the `precondition` in `lifecycle` whether a value that is not decided at synthesis time is in the expected range. If the condition is not met, you get an error. If the value is known at `plan` time, it fails at `plan`. If it is not decided until `apply`, it fails at `apply`.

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
        errorMessage: "replicas must be 3 or less",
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
│ replicas must be 3 or less
$ cdktn diff guard --app "npx tsx guard.ts" --output guard.out --var replicas=2
Plan: 1 to add, 0 to change, 0 to destroy.
```

`postcondition` checks the value after the resource is created. To check the value of a variable, you can also use `addValidation` of `TerraformVariable` ([Variables, outputs, and locals](variables.md)).
