# `cdktn diff`: check changes

`cdktn diff` corresponds to Terraform's `plan`. You use it before you apply, to check what will be created, changed, and removed. Here we add a variable and outputs to the two stacks in `~/multi` and use them.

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

If you run it without a stack name, there is more than one stack, so it asks which one to target.

```console
$ cdktn diff

Usage Error: Found more than one stack, please specify a target stack. Run cdktn diff <stack> with one of these stacks: app, base
```

Pass the name of a stack.

```console
$ cdktn diff base
Plan: 1 to add, 0 to change, 0 to destroy.

Changes to Outputs:
  + config_path                                    = "base.conf"
  + cross-stack-output-local_filebase-conffilename = (sensitive value)
  + region_value                                   = (sensitive value)

─────────────────────────────────────────────────────────────────────────────
```

This is a plan that creates the one resource in `base`. `Changes to Outputs` shows that output values change. A `sensitive` output is shown as `(sensitive value)`, with its value hidden.

## `--skip-synth`: skip synthesis

`cdktn diff` starts over from synthesis on every run. When you know that `cdktf.out/` already holds the latest configuration, you can skip it with `--skip-synth`. First apply `base` to bring the state up to date.

```console
$ cdktn deploy base --auto-approve
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
```

Change the default value of `region` in `main.ts`. `cdktn diff` with `--skip-synth` does not reread `main.ts` and uses the result of the previous synthesis, so it does not notice the change.

```console
$ sed -i 's/ap-northeast-1/us-east-1/' main.ts
$ cdktn diff base --skip-synth
base  No changes. Your infrastructure matches the configuration.
$ cdktn diff base
Plan: 1 to add, 0 to change, 1 to destroy.
```

`--skip-synth` uses the synthesized result as it is, so do not pass it after you edit `main.ts`. It is fine only when you reuse the same synthesis many times. For example, in CI you run `cdktn synth` once and then run `diff` for several stacks in a row.

## `--refresh-only`: check changes made outside Terraform

With `--refresh-only`, it ignores changes in the code and checks only whether the resources it manages were changed outside Terraform. Try deleting `base.conf` without going through `cdktn`.

```console
$ rm cdktf.out/stacks/base/base.conf
$ cdktn diff base --refresh-only
base  Note: Objects have changed outside of OpenTofu

OpenTofu detected the following changes made outside of OpenTofu since the
last "tofu apply" which may have affected this plan:
base    # local_file.base-conf (base-conf) has been deleted
```

`Objects have changed outside of OpenTofu` is a notice that the record in the state and the actual resource differ. This plan only records the difference in the state and does not recreate the resource.

## Options

| Option | Contents |
|---|---|
| `-a`, `--app`, `-o`, `--output` | The same as for `cdktn synth` ([`cdktn synth`: write the Terraform configuration](../synth/synth.md)) |
| `--skip-synth` | Skips synthesis and uses the existing configuration in `cdktf.out/` |
| `--refresh-only` | Checks only the changes made outside Terraform, not changes in the code |
| `--var`, `--var-file` | Passes variable values ([`--var` / `--var-file`: pass variables](variables.md)) |
| `--terraform-parallelism` | Passes the parallelism to Terraform as `-parallelism`. It cannot be used with the HCP Terraform backend |
| `--migrate-state` | Approves a state migration after you switch backends |
| `--skip-provider-lock` | Stops the provider lock update (`providers lock`) that `cdktn` runs. It can cause problems with HCP Terraform |
| `--no-color` | Prints no colors or decorations |

`cdktn diff` also has the alias `plan`.
