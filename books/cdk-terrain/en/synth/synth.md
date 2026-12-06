# `cdktn synth`: write the Terraform configuration

Let's look at what `cdktn synth` writes, using an application with more than one stack. The `base` stack creates one configuration file, and the `app` stack writes that file's name into its own configuration file.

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

After `Generated Terraform code for the stacks:`, the names of the synthesized stacks are listed. Look under `cdktf.out/`.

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

The `dependencies` in `manifest.json` show that `app` depends on `base`. Because `AppStack` used `base.config.filename`, `cdktn` recorded the dependency automatically. `cdktn deploy` applies the stacks in the order of these dependencies.

To see how the dependency is written in the configuration of the two stacks, check `cdk.tf.json`. `base` gets an `output` that prints the file name, and `app` gets a `terraform_remote_state` that reads that output.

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

When you use an attribute of a resource in another stack, `cdktn` adds an output value to the stack that is referenced and adds a `terraform_remote_state` that reads that output to the stack that references it. Outputs between stacks are written with `"sensitive": true` regardless of their value. The location of the state (`config.path`) is built from the backend configuration of the referenced stack.

## When synthesis fails

`cdktn synth` validates the configuration inside `app.synth()`. If a stack has a resource but no construct for the resource's provider, validation fails. The following application creates a `File` without creating a `LocalProvider`.

```ts
import { App, TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";

const app = new App();
const stack = new TerraformStack(app, "broken");
new File(stack, "orphan", { filename: "orphan.txt", content: "no provider\n" });
app.synth();
```

With `--app`, you can specify a command other than the `app` in `cdktf.json`. With `--output`, you also change the output directory.

```console
$ cdktn synth --app "npx tsx broken.ts" --output cdktf-broken.out
Error: Validation failed with the following errors:
  [broken] Found resources without a matching provider construct. Please make sure to add provider constructs [e.g. new RandomProvider(...)] to your stack 'broken' for the following providers: local

If you wish to ignore these validations, pass 'skipValidation: true' to your App configuration.
```

To skip the validation itself, use `new App({ skipValidation: true })`.

## Options

| Option | Contents |
|---|---|
| `-a`, `--app` | The command that runs the application. Defaults to `app` in `cdktf.json` |
| `-o`, `--output` | Where the synthesized configuration goes. Defaults to `output` in `cdktf.json`, or `cdktf.out` if that is absent |
| `--check-code-maker-output` | Checks whether `.gen/` has been generated. By default it checks when providers or modules are written in `cdktf.json` |
| `--hcl` | Writes HCL ([`--hcl`: write HCL](hcl.md)) |
| `--show-performance-info` | Shows the execution time and memory usage |

`cdktn synth` also has the alias `synthesize`.
