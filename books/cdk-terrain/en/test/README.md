# Testing

Applying infrastructure code to check it takes effort and time, and when it fails it affects real resources. A `cdktn` application can check the synthesized result (JSON), so before you apply, you can check with ordinary tests that the configuration is what you intended. `cdktn` provides the `Testing` class and jest matchers. This book uses jest.

## Prepare for testing

The TypeScript template of `cdktn init` comes with `jest.config.js`, `setup.js`, and `__tests__/`. However, `cdktn provider add` removes `devDependencies` ([`cdktn provider add`: add a provider](../providers/add.md)). If `npm test` fails with `jest: not found`, restore them with `npm install`.

```console
$ npm install
added 295 packages in 2s
```

## What to test

To make testing easy, separate the stack from the application and write it as a class. As the example, take a stack that receives a list of environments and creates a `File` for each environment.

```ts
import { Construct } from "constructs";
import { TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

export interface ConfigStackProps {
  readonly environments: string[];
}

export class ConfigStack extends TerraformStack {
  constructor(scope: Construct, id: string, props: ConfigStackProps) {
    super(scope, id);
    new LocalProvider(this, "local");
    props.environments.forEach((env) => {
      new File(this, `config-${env}`, {
        filename: `${env}.conf`,
        content: `env=${env}\n`,
      });
    });
  }
}
```

## Check resources

Create a test `App` with `Testing.app()`, create the stack, and synthesize it with `Testing.synth(stack)`. The synthesized result is a JSON string, and you check it with `toHaveResource` and `toHaveResourceWithProperties`.

```ts
import "cdktn/lib/testing/adapters/jest";
import { Testing } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { ConfigStack } from "../lib-stack";

describe("ConfigStack", () => {
  it("creates a File for each environment", () => {
    const app = Testing.app();
    const stack = new ConfigStack(app, "test", {
      environments: ["dev", "prod"],
    });
    const synthesized = Testing.synth(stack);

    expect(synthesized).toHaveResource(File);
    expect(synthesized).toHaveResourceWithProperties(File, {
      filename: "prod.conf",
      content: "env=prod\n",
    });
  });

  it("matches the snapshot", () => {
    const app = Testing.app();
    const stack = new ConfigStack(app, "snap", { environments: ["dev"] });
    expect(Testing.synth(stack)).toMatchSnapshot();
  });

  it("is valid Terraform", () => {
    const app = Testing.app();
    const stack = new ConfigStack(app, "valid", { environments: ["dev"] });
    expect(Testing.fullSynth(stack)).toBeValidTerraform();
  });
});
```

```console
$ npm test
 PASS  __tests__/config-stack-test.ts
 › 1 snapshot written.
 PASS  __tests__/main-test.ts

Snapshot Summary
 › 1 snapshot written from 1 test suite.

Test Suites: 2 passed, 2 total
Tests:       1 todo, 3 passed, 4 total
Snapshots:   1 written, 1 total
Time:        1.098 s
Ran all test suites.
```

The three tests differ in the strength of the check.

| Check | Contents |
|---|---|
| `toHaveResource`, `toHaveResourceWithProperties` | Check whether a resource of the specified class exists with the specified attributes. For data sources and providers there are `toHaveDataSource` and `toHaveProvider`, and their `...WithProperties` versions |
| `toMatchSnapshot` | Compares the whole synthesized JSON with a saved snapshot. The first run writes it, and later runs fail if there is a difference |
| `toBeValidTerraform` | Actually writes files with `Testing.fullSynth` and runs `validate` of Terraform or OpenTofu |

`toPlanSuccessfully` runs the same written output through `plan`. `toBeValidTerraform` and `toPlanSuccessfully` call a command such as `terraform` and download providers, so they need a network and take time.

`toBeValidTerraform` and `toPlanSuccessfully` pick the command in the same order as `cdktn` does. If the environment variable `TERRAFORM_BINARY_NAME` is set, it calls that. If not, it calls `tofu` when `targetVersions` in `cdktf.json` lists only OpenTofu, and `terraform` otherwise. The example on this page is a project created with `--target=opentofu`, so `tofu` is called.

## Defaults of `Testing.app()`

`Testing.synth` synthesizes in memory without going through `cdktn`, so `cdktf.json` is not read. `Testing.app()` enables by default the two flags that `cdktn init` writes to `context` (`failOnConstructsOutsideOfStacks` and `canonicalAssetHashes`). The `cdktn` version is fixed to `stubbed`. An application that uses values you added to `context` in `cdktf.json` yourself passes them with `Testing.app({ context: { ... } })`.
