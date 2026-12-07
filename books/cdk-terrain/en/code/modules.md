# Modules

There are two ways to use a Terraform module from a `cdktn` application. One is to generate classes for the module's inputs and outputs with `cdktn get`. The other is to call the module directly with `TerraformHclModule`, without generating a class. Both ways work for modules in a local directory and for registry modules.

As the example module, we use a small one that takes an input `name` and outputs a greeting string as `message`.

```hcl
variable "name" {
  type = string
}

resource "terraform_data" "greeting" {
  input = "Hello, ${var.name}!"
}

output "message" {
  value = terraform_data.greeting.output
}
```

## Call it with a generated class

Write the module in `terraformModules` in `cdktf.json` and run `cdktn get` ([`cdktn get`: generate bindings](../providers/get.md)).

```console
$ jq '.terraformModules = ["./modules/greeting"]' cdktf.json > cdktf.json.new && mv cdktf.json.new cdktf.json
$ cdktn get
Generated typescript constructs in the output directory: .gen
```

The `Greeting` class now exists under `.gen/modules/`. A `variable` of the module becomes a setting, and an `output` becomes a property whose name ends in `...Output`.

## `TerraformHclModule`: call it without a class

`TerraformHclModule` calls the module you give as `source` with untyped inputs and outputs. It needs no `cdktn get`, so it is handy when you use a module only once. You pass inputs in `variables` and read outputs with `getString` and the like.

```ts
import {
  App,
  TerraformHclModule,
  TerraformOutput,
  TerraformStack,
} from "cdktn";
import { Greeting } from "./.gen/modules/modules/greeting";

const app = new App();
const stack = new TerraformStack(app, "mod");

const generated = new Greeting(stack, "generated", { name: "world" });
const raw = new TerraformHclModule(stack, "raw", {
  source: "./modules/greeting",
  variables: { name: "again" },
});

new TerraformOutput(stack, "generated_message", {
  value: generated.messageOutput,
});
new TerraformOutput(stack, "raw_message", { value: raw.getString("message") });
app.synth();
```

```console
$ cdktn synth --app "npx tsx mod.ts" --output mod.out
Generated Terraform code for the stacks: mod
$ jq '.module | map_values({name, source})' mod.out/stacks/mod/cdk.tf.json
{
  "generated": {
    "name": "world",
    "source": "./assets/__cdktf_module_asset_26CE565C/BFD9E81E47249B202473F4239BE1DB2B"
  },
  "raw": {
    "name": "again",
    "source": "./assets/__cdktf_module_asset_26CE565C/BFD9E81E47249B202473F4239BE1DB2B"
  }
}
```

Both kinds of class rewrite the module's `source` to a copy under `assets/` in the stack's directory. A local module is read by Terraform with `cdktf.out/stacks/mod/` as the working directory, so it would not be found with its original relative path.

```console
$ ls mod.out/stacks/mod
assets  cdk.tf.json  settings.tf.json  settings.tofu.json
$ cdktn deploy mod --app "npx tsx mod.ts" --output mod.out --auto-approve
raw_message = "Hello, again!"
mod
  generated_message = Hello, world!
  raw_message = Hello, again!
```

## Which one to use

With a generated class, the input names and types are covered by code completion and type checking, and the outputs become named properties. When you rewrite the module, regenerate with `cdktn get`. `TerraformHclModule` needs no generation, and you pass input and output names as strings. It suits cases where you use few modules and prefer convenience to type checking.

If you write a registry module in `terraformModules` in the form `namespace/name/provider@version-constraint`, you can generate a class with `cdktn get` in the same way. For example, `hashicorp/dir/template@~> 1.0` gives the `Dir` class.
