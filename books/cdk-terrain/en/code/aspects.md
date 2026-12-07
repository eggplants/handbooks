# Aspects, assets, and escape hatches

For settings that typed classes cannot express, and for rules you want to apply to the whole application, `cdktn` has Aspects, which walk the tree, assets, which handle files, and escape hatches, which rewrite the generated configuration directly.

## `Aspect`: walk the tree and check it

An `Aspect` is a mechanism that walks the construct tree before synthesis. The `visit` method of a class that implements `IAspect` is called for every construct in the tree. With `Annotations`, you can record warnings and errors.

The following Aspect adds a warning to every `File` whose file permission is not `0644`. The `filePermission` of `local_file` is `0777` if you omit it.

```ts
import {
  Annotations,
  App,
  Aspects,
  IAspect,
  TerraformStack,
} from "cdktn";
import { IConstruct } from "constructs";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

class RequireReadableOnly implements IAspect {
  visit(node: IConstruct) {
    if (node instanceof File && node.filePermissionInput !== "0644") {
      Annotations.of(node).addWarning(
        "file_permission is not 0644. The default 0777 grants execute permission",
      );
    }
  }
}

const app = new App();
const stack = new TerraformStack(app, "asp");
new LocalProvider(stack, "local");
new File(stack, "strict", {
  filename: "strict.txt",
  content: "a",
  filePermission: "0644",
});
new File(stack, "loose", { filename: "loose.txt", content: "b" });
Aspects.of(stack).add(new RequireReadableOnly());
app.synth();
```

```console
$ cdktn synth --app "npx tsx asp.ts" --output asp.out
Generated Terraform code for the stacks: asp
$ jq '.stacks.asp.annotations | map({constructPath, level, message})' asp.out/manifest.json
[
  {
    "constructPath": "asp/loose",
    "level": "@cdktf/warn",
    "message": "file_permission is not 0644. The default 0777 grants execute permission"
  }
]
```

The warning was added to `loose` only. `cdktn synth` also prints warnings as `WARN [path]: message` lines, but on a terminal the spinner's updates sometimes erased this line. It stays in `annotations` in `manifest.json`. To check `strict`, read a property that returns the value you passed in the settings, such as `node.filePermissionInput`. `node.filePermission` returns a token that stands for the value after the apply, so comparing it with `"0644"` never matches.

If you use `addError`, you can make synthesis fail. You use it to check organizational rules (such as a forgotten tag or a ban on public settings) before you apply.

## `TerraformAsset`: bring files into the stack

`TerraformAsset` copies a local file or directory into `assets/` in the stack's directory and returns its path. Local modules are copied by the same mechanism.

```ts
import { App, AssetType, TerraformAsset, TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

const app = new App();
const stack = new TerraformStack(app, "asset");
new LocalProvider(stack, "local");
const asset = new TerraformAsset(stack, "modules", {
  path: "./modules/greeting",
  type: AssetType.DIRECTORY,
});
new File(stack, "assetpath", { filename: "asset.txt", content: asset.path });
app.synth();
```

```console
$ cdktn synth --app "npx tsx asset.ts" --output asset.out
Generated Terraform code for the stacks: asset
$ jq '.resource.local_file.assetpath.content' asset.out/stacks/asset/cdk.tf.json
"assets/modules/BFD9E81E47249B202473F4239BE1DB2B"
$ ls asset.out/stacks/asset/assets
modules
```

The name of the asset directory is decided from a hash of its contents. In a project where `canonicalAssetHashes` in `cdktf.json` is `true`, the hash also includes the file type, the permissions, and the path relative to the asset root, so it does not depend on where you checked the project out.

## `addOverride`: rewrite the generated configuration

For settings that typed classes do not support, and for items that are not in the provider bindings, `addOverride` lets you rewrite an item of the synthesized JSON directly. The first argument is the path inside the resource's JSON, and the second is the value.

```ts
import { App, TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

const app = new App();
const stack = new TerraformStack(app, "override2");
new LocalProvider(stack, "local");
const file = new File(stack, "f", { filename: "f.txt", content: "a" });
file.addOverride("file_permission", "0600");
file.addOverride("lifecycle.ignore_changes", ["content"]);
app.synth();
```

```console
$ cdktn synth --app "npx tsx override2.ts" --output override2.out
Generated Terraform code for the stacks: override2
$ jq '.resource.local_file.f | {file_permission, lifecycle}' override2.out/stacks/override2/cdk.tf.json
{
  "file_permission": "0600",
  "lifecycle": {
    "ignore_changes": [
      "content"
    ]
  }
}
```

Write the path in Terraform's `snake_case`, not as a TypeScript property name. `addOverride` can write settings that do not pass type checking, so use it as a temporary measure until `cdktn` supports them.
