# Resources and data sources

The resources and data sources of a provider are all classes of the same shape. You write `new ClassName(scope, id, config)`, and the setting names turn Terraform's `snake_case` into `camelCase` (`file_permission` becomes `filePermission`). You can read the attributes of a resource as properties.

The following stack covers references to resource attributes, dependencies, lifecycle, switching providers, and data sources.

```ts
import { Construct } from "constructs";
import { App, DataResource, TerraformStack } from "cdktn";
import { DataLocalFile } from "@cdktn/provider-local/lib/data-local-file";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

class ResStack extends TerraformStack {
  constructor(scope: Construct, id: string) {
    super(scope, id);
    new LocalProvider(this, "local");
    const alt = new LocalProvider(this, "alt", { alias: "alt" });

    const greeting = new File(this, "greeting", {
      filename: "greeting.txt",
      content: "Hello\n",
    });
    console.log(greeting.filename);

    new File(this, "copy", {
      filename: "copy.txt",
      content: greeting.content,
      provider: alt,
      dependsOn: [greeting],
      lifecycle: {
        preventDestroy: true,
        ignoreChanges: ["content"],
      },
    });

    const existing = new DataLocalFile(this, "existing", {
      filename: greeting.filename,
    });
    new DataResource(this, "marker", {
      input: { digest: existing.contentSha256 },
    });
  }
}

const app = new App();
new ResStack(app, "res");
app.synth();
```

```console
$ cdktn synth --app "npx tsx res.ts" --output res.out
${TfToken[TOKEN.0]}
Generated Terraform code for the stacks: res
```

## A reference to an attribute becomes a token

What `console.log(greeting.filename)` printed was `${TfToken[TOKEN.0]}`, not `greeting.txt`. An attribute of a resource returns not the value itself but a token that stands for a Terraform expression. Some values are not decided until the apply is done (`id`, and values that other resources create), so you cannot read the value at synthesis time. The token is replaced with a Terraform expression (`${local_file.greeting.content}`) at synthesis.

![While the application runs, it returns tokens. Synthesis turns them into Terraform expressions, and the values are decided after the apply.](../images/token-resolve.svg)

```console
$ jq '.resource.local_file.copy.content' res.out/stacks/res/cdk.tf.json
"${local_file.greeting.content}"
```

A token looks like a string, but what it holds is a reference to an expression. Comparing it inside the application, as in `if (greeting.filename === "greeting.txt")`, gives no meaningful result. Leave calculations on tokens to Terraform's functions and operators ([Functions and operators](functions.md)).

## `dependsOn`: declare a dependency

When you use an attribute of another resource, Terraform works out the dependency and decides the order. When you use no attribute but want to fix the order, pass the resource to `dependsOn`.

```console
$ jq '.resource.local_file.copy.depends_on' res.out/stacks/res/cdk.tf.json
[
  "local_file.greeting"
]
```

## `lifecycle`: control recreation and deletion

`lifecycle` corresponds to Terraform's `lifecycle` block.

| Key | Contents |
|---|---|
| `createBeforeDestroy` | When recreating, creates the new resource first |
| `preventDestroy` | Makes it an error when the plan would delete the resource |
| `ignoreChanges` | Leaves changes to the specified attributes out of the plan. `"all"` means every attribute |
| `replaceTriggeredBy` | Recreates this resource when the specified resource or attribute changes |
| `precondition`, `postcondition` | Check a condition before and after creation |

```console
$ jq '.resource.local_file.copy.lifecycle' res.out/stacks/res/cdk.tf.json
{
  "ignore_changes": [
    "content"
  ],
  "prevent_destroy": true
}
```

## `provider`: switch providers

When you use the same provider more than once with different settings, create a provider with an `alias` and pass it to the resource's `provider`.

```console
$ jq '.provider, .resource.local_file.copy.provider' res.out/stacks/res/cdk.tf.json
{
  "local": [
    {},
    {
      "alias": "alt"
    }
  ]
}
"local.alt"
```

## Data sources

A data source reads something that already exists. You create it like a resource and refer to its attributes. `DataLocalFile` is the `local_file` data source, and it reads the contents of the file at `filename`.

```console
$ jq '.data' res.out/stacks/res/cdk.tf.json
{
  "local_file": {
    "existing": {
      "//": {
        "metadata": {
          "path": "res/existing",
          "uniqueId": "existing"
        }
      },
      "filename": "${local_file.greeting.filename}"
    }
  }
}
```

Some resources need no provider. `cdktn`'s `DataResource` is Terraform's built-in `terraform_data`, which saves a value in the state or serves as a trigger to recreate other resources. In the example above, it saves the data source's `contentSha256` in `input`.

## List of meta-arguments

Besides `dependsOn`, `lifecycle`, and `provider`, a resource takes four more arguments. `count` and `forEach` can also be used on data sources.

| Argument | Contents |
|---|---|
| `count`, `forEach` | Create multiple resources ([Loops and conditions](iterators.md)) |
| `provisioners` | Run commands after a resource is created or before it is destroyed. `LocalExecProvisioner`, `RemoteExecProvisioner`, and `FileProvisioner` |
| `connection` | The connection that the `remote-exec` and `file` provisioners use. `SSHProvisionerConnection` or `WinrmProvisionerConnection` |
