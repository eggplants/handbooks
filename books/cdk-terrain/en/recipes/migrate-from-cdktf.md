# Migrate from CDKTF

When you move a project made with CDKTF to `cdktn`, what changes are the package names, the names in `import`, and the command names. The configuration file `cdktf.json` and the `CDKTF_` prefix of environment variables do not change. The logical IDs of resources do not change either, so you can keep using the state as it is. Here we move a project that was created with CDKTF 0.21.0 and already applied.

```ts
import { Construct } from "constructs";
import { App, TerraformOutput, TerraformStack } from "cdktf";
import { RandomProvider } from "@cdktf/provider-random/lib/provider";
import { StringResource } from "@cdktf/provider-random/lib/string-resource";
import { File } from "@cdktf/provider-local/lib/file";
import { LocalProvider } from "@cdktf/provider-local/lib/provider";

class MyStack extends TerraformStack {
  constructor(scope: Construct, id: string) {
    super(scope, id);
    new RandomProvider(this, "random");
    new LocalProvider(this, "local");
    const token = new StringResource(this, "token", { length: 8, special: false });
    const file = new File(this, "greeting", {
      filename: "greeting.txt",
      content: `token=${token.result}`,
    });
    new TerraformOutput(this, "path", { value: file.filename });
  }
}

const app = new App();
new MyStack(app, "legacy");
app.synth();
```

## State before the migration

A CDKTF project depends on `cdktf` and `@cdktf/provider-*`, and `main.ts` imports them. The state is in `terraform.legacy.tfstate`.

```console
$ cd ~/legacy
$ grep -E '"cdktf|"@cdktf' package.json
    "get": "cdktf get",
    "synth": "cdktf synth",
    "@cdktf/provider-local": "^11.1.1",
    "@cdktf/provider-random": "^12.0.1",
    "cdktf": "^0.21.0",
$ ls terraform.legacy.tfstate
terraform.legacy.tfstate
```

## Replace the packages and `import`

Remove the CDKTF packages and install the corresponding `cdktn` packages.

| CDKTF | CDKTN |
|---|---|
| `cdktf` | `cdktn` |
| `cdktf-cli` | `cdktn-cli` |
| `@cdktf/provider-*` | `@cdktn/provider-*` |

```console
$ npm uninstall cdktf @cdktf/provider-random @cdktf/provider-local --legacy-peer-deps
removed 102 packages in 407ms
$ npm install cdktn @cdktn/provider-random @cdktn/provider-local
added 3 packages in 6s
```

Rewrite the `import` in `main.ts` too. You only replace `cdktf` with `cdktn` and `@cdktf/provider-` with `@cdktn/provider-`, and the class names stay the same.

```console
$ sed -i 's/from "cdktf"/from "cdktn"/; s#@cdktf/provider-#@cdktn/provider-#' main.ts
$ grep import main.ts
import { Construct } from "constructs";
import { App, TerraformOutput, TerraformStack } from "cdktn";
import { RandomProvider } from "@cdktn/provider-random/lib/provider";
import { StringResource } from "@cdktn/provider-random/lib/string-resource";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";
```

## Check the diff with `cdktn`

Replace the `cdktf` commands with `cdktn`. First check with `cdktn diff` that the existing resources have no changes. This project has no `targetVersions`, so to run it with OpenTofu we set the environment variable `TERRAFORM_BINARY_NAME`.

```console
$ TERRAFORM_BINARY_NAME=tofu cdktn diff
legacy  random_string.token: Refreshing state... [id=22MrkyGY]
legacy  local_file.greeting: Refreshing state... [id=008d91cef99261e4d57ec907935700e17e4b57f5]
legacy  No changes. Your infrastructure matches the configuration.
```

If it prints `No changes.`, the state and the code match. Because the logical IDs did not change, Terraform treated the existing resource as the same one. When the provider version changes, `cdktn` updates the provider's lock file.

## Points to watch in a migration

- **Pin TypeScript below 7.** jsii does not yet support the native implementation of TypeScript 7, so the template of `cdktn init` limits `typescript` to below 7. The CDKTF 0.21.0 template has no such limit, so the latest TypeScript gets installed and `ts-node` stops working. In a project you migrate, pin it below 7, as in `npm install typescript@5`.
- The `app` in `cdktf.json` works as it is. Even `npx ts-node main.ts` still works. The new template uses `npx tsx main.ts`.
- `targetVersions` and `validateInstalledBinary` of `cdktn` are keys that did not exist in the `cdktf.json` of CDKTF. Add them if you need them ([`cdktf.json`: the project configuration file](../project/config.md)).
- In other languages, the package names change as follows.

| Language | `cdktn` package |
|---|---|
| Python | `cdktn` on PyPI (the module is `cdktn`) |
| Java | `io.cdktn:cdktn` on Maven |
| C# | `Io.Cdktn` on NuGet |
| Go | `github.com/open-constructs/cdk-terrain-go/cdktn` |
