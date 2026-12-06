# Stacks and constructs

A `cdktn` application is built as a tree of constructs. `App` is the root, `TerraformStack`s sit under it, and under a stack sit the Terraform elements: providers, resources, variables, and outputs. Each element is an instance of a class that extends `Construct` from the `constructs` library.

![Stacks sit under `App`, and constructs sit under each stack. The position of each construct becomes its path and its logical ID.](../images/construct-tree.svg)

The stack is also the unit of applying. Each stack gets its own Terraform working directory, state, and backend. A construct is a component that combines several resources, and you can also write your own class for it.

## The tree path and your own construct

The following application creates your own construct, `ConfigFile`, which combines two `File`s, and places two of them under the stack.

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

Every class takes `(scope, id, config)` as constructor arguments, in that order. `scope` is the parent construct that contains the new one, and you pass `this`. `id` is a name that is unique under the parent. The string you get by following the `id`s from the parent down to the child is the construct's path (`node.path`). The paths of the `File`s inside `ConfigFile` are `lib/dev/file` and `lib/prod/file`.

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

## The logical ID comes from the path

At synthesis, the names of Terraform resources (logical IDs) are built from the path. A construct placed directly under the stack uses its `id` as the logical ID as it is (`top`). A construct placed deeper gets the path below the stack joined into a name, followed by a hash built from the whole path (`prod_file_A9F1BAF0`). Because the hash is built from the whole path, constructs at different positions that the joined name alone could not tell apart also get different logical IDs.

The logical ID is the name that identifies a resource in Terraform's state. If you change a construct's `id` or move it, the logical ID changes, and Terraform decides to delete the old resource and create a new one. `overrideLogicalId` fixes the logical ID.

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

## Constraints on `id`

If you place constructs with the same `id` under the same parent, you get an error.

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

The `id` of a stack cannot contain whitespace, `*`, `?`, `[`, `]`, `{`, `}`, or `!`. When you specify a stack name as a pattern, as in `cdktn deploy "*"`, `*` and the others would no longer be told apart from pattern characters.

## You cannot place them outside a stack

In a project where `failOnConstructsOutsideOfStacks` in `cdktf.json` is `true`, placing a construct that is not a stack directly under `App` makes synthesis fail. Try creating a `TerraformVariable` under `app`.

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

## Declare stack dependencies explicitly

When there is a reference between stacks, the dependency is recorded automatically ([`cdktn synth`: write the Terraform configuration](../synth/synth.md)). Even when there is no reference, if you want to fix the order of applying, declare it explicitly with `addDependency`.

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
