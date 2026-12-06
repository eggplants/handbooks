# `--hcl`: write HCL

By default, `cdktn synth` writes JSON, as `cdk.tf.json`. With `--hcl`, it writes the Terraform configuration as HCL, in `cdk.tf`. HCL is easier to read than JSON, so you use it when you review the generated configuration or pass it as HCL to another tool.

```console
$ cd ~/multi
$ cdktn synth --hcl --output cdktf-hcl.out

Generated Terraform code for the stacks: app, base
$ ls cdktf-hcl.out/stacks/base
cdk.tf  metadata.json  settings.tf.json  settings.tofu.json
```

`cdk.tf` was created instead of `cdk.tf.json`, and `metadata.json` was added to the same directory. Look at the `cdk.tf` of the `app` stack.

```console
$ cat cdktf-hcl.out/stacks/app/cdk.tf
terraform {
  required_providers {
    local = {
      version = "2.9.1"
      source  = "hashicorp/local"
    }
  }
  backend "local" {
    path = "/home/alice/multi/terraform.app.tfstate"
  }


}

provider "local" {
}
resource "local_file" "app-conf" {
  content  = <<EOF
base=${data.terraform_remote_state.cross-stack-reference-input-base.outputs.cross-stack-output-local_filebase-conffilename}

EOF
  filename = "app.conf"
}
data "terraform_remote_state" "cross-stack-reference-input-base" {
  backend   = "local"
  workspace = "${terraform.workspace}"
  config = {
    path = "/home/alice/multi/terraform.base.tfstate"
  }
}
```

The same contents as the JSON are written as `terraform`, `provider`, `resource`, and `data` blocks. The `data "terraform_remote_state"` that was created for the reference between stacks is also included as it is.

## Switch with the environment variable `SYNTH_HCL_OUTPUT`

`cdktn diff` and `cdktn deploy` have no `--hcl`. To run them with HCL output, run `cdktn` with the environment variable `SYNTH_HCL_OUTPUT` set to `true` or `1`. `cdktn synth --hcl` also passes this environment variable to the application to enable HCL output.

```console
$ SYNTH_HCL_OUTPUT=true cdktn diff base --output hcl-diff.out
Plan: 1 to add, 0 to change, 0 to destroy.
```

**Passing `hclOutput: true` to `App` does not produce HCL when you run through `cdktn`.** This is because `cdktn` always sets `SYNTH_HCL_OUTPUT` when it runs the application. The value is `true` if HCL was chosen with `--hcl` or the environment variable, and `false` if it was not. On the application side, this environment variable takes priority over the setting.

```ts
import { App, TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

const app = new App({ hclOutput: true });
const stack = new TerraformStack(app, "hclapp");
new LocalProvider(stack, "local");
new File(stack, "f", { filename: "f.txt", content: "x" });
app.synth();
```

```console
$ cdktn synth --app "npx tsx hclapp.ts" --output hclapp.out

Generated Terraform code for the stacks: hclapp
$ ls hclapp.out/stacks/hclapp
cdk.tf.json  settings.tf.json  settings.tofu.json
$ SYNTH_HCL_OUTPUT=1 cdktn synth --app "npx tsx hclapp.ts" --output hclapp2.out

Generated Terraform code for the stacks: hclapp
$ ls hclapp2.out/stacks/hclapp
cdk.tf  metadata.json  settings.tf.json  settings.tofu.json
```

Although we passed `hclOutput: true`, the first run produced `cdk.tf.json`. The second run, with the environment variable, produced `cdk.tf`. The `App` setting takes effect when you run the application directly, without `cdktn`, as in `npx tsx main.ts`, and when you synthesize in a unit test.

## Do not mix JSON and HCL in one output directory

If a `cdk.tf.json` from an earlier synthesis remains in the output directory, Terraform reads it together with the `cdk.tf` that `--hcl` wrote. The same resources and outputs are defined twice, and `cdktn diff` fails.

```console
$ cdktn synth --hcl

Generated Terraform code for the stacks: app, base
$ cdktn diff base
│ Error: Duplicate output definition
│
│   on cdk.tf.json line 15, in output:
│   15:     "cross-stack-output-local_filebase-conffilename": {
│
│ An output named "cross-stack-output-local_filebase-conffilename" was
│ already defined at cdk.tf:25,1-56. Output names must be unique within a
│ Error: Duplicate output definition
│
│   on cdk.tf.json line 15, in output:
│   15:     "cross-stack-output-local_filebase-conffilename": {
│
│ An output named "cross-stack-output-local_filebase-conffilename" was
│ already defined at cdk.tf:25,1-56. Output names must be unique within a
│ Error: Duplicate output definition
│
│   on cdk.tf.json line 15, in output:
│   15:     "cross-stack-output-local_filebase-conffilename": {
│
│ An output named "cross-stack-output-local_filebase-conffilename" was
│ already defined at cdk.tf:25,1-56. Output names must be unique within a
│ Error: Duplicate output definition
│
│   on cdk.tf.json line 15, in output:
│   15:     "cross-stack-output-local_filebase-conffilename": {
│
│ An output named "cross-stack-output-local_filebase-conffilename" was
│ already defined at cdk.tf:25,1-56. Output names must be unique within a
│ Error: Duplicate output definition
│
│   on cdk.tf.json line 15, in output:
│   15:     "cross-stack-output-local_filebase-conffilename": {
│
│ An output named "cross-stack-output-local_filebase-conffilename" was
│ already defined at cdk.tf:25,1-56. Output names must be unique within a
```

When you switch formats, use separate output directories or delete the old files.

```console
$ rm cdktf.out/stacks/base/cdk.tf cdktf.out/stacks/app/cdk.tf
```
