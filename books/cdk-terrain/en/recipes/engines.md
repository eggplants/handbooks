# Switch between OpenTofu and Terraform

`cdktn` works with both Terraform and OpenTofu. When you want to switch, or want to write code that works on both, there are three things to check: the command that is called, the version constraints written into the configuration, and the functions you can use. There is also a setting that checks the binary's version before it runs.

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

## The command that is called

The project was created with `--target=both`, so `targetVersions` in `cdktf.json` lists both Terraform and OpenTofu. In that case, `cdktn` calls `terraform`. You specify the command with `--binary` or the environment variable `TERRAFORM_BINARY_NAME`.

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

`--binary` and `TERRAFORM_BINARY_NAME` take priority over `targetVersions`. For a project that always runs on OpenTofu, if you list only OpenTofu in `targetVersions`, you need neither the option nor the environment variable.

## Version constraints written into the configuration

`targetVersions` becomes the `required_version` of the synthesized configuration. Terraform reads `settings.tf.json`, and OpenTofu reads `settings.tofu.json`.

```console
$ cdktn synth
Generated Terraform code for the stacks: engines
$ jq -c . cdktf.out/stacks/engines/settings.tf.json cdktf.out/stacks/engines/settings.tofu.json
{"terraform":{"required_version":">= 1.5.7"}}
{"terraform":{"required_version":">= 1.6.0"}}
```

OpenTofu 1.8 and later read a file with the `.tofu` extension instead of the `.tf` file of the same name. OpenTofu 1.12 and later read `required_version` only from `.tofu` files. For this reason, `cdktn` writes two files, one for Terraform and one for OpenTofu, so that each carries only its own constraint.

## Usable functions depend on the target version

Some functions of `Fn` can be used only from a specific version, and `cdktn` checks them against `targetVersions` at synthesis ([Functions and operators](../code/functions.md)).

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

`ephemeralasnull` can be used in Terraform 1.10 and later and in OpenTofu 1.11 and later. In a `both` project, the lowest version of neither target satisfies this function's requirement, so errors appeared for both Terraform and OpenTofu. If you target only Terraform 1.10 and later, synthesis passes.

```console
$ jq '.targetVersions = {"terraform": ">=1.10.0"}' cdktf.json > cdktf.json.new && mv cdktf.json.new cdktf.json
$ cdktn synth --app "npx tsx ephemeral.ts" --output ephemeral.out
Generated Terraform code for the stacks: ephemeral
```

## Enable the binary check

If you set `validateInstalledBinary` in `cdktf.json` to `true`, `cdktn diff`, `deploy`, and `destroy` check before they run whether the installed command is within the range of `targetVersions` ([`cdktf.json`: the project configuration file](../project/config.md)). This prevents you from switching by mistake and applying with a version outside the target.
