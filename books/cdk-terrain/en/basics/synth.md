# Write resources and run `cdktn synth`

The skeleton stack is empty, so let's add something to create. We use the `local` provider, which creates files on your machine. You add a provider with `cdktn provider add`.

```console
$ cdktn provider add local
[2026-12-07T07:15:17.141] [INFO] default - Checking whether pre-built provider exists for the following constraints:
  provider: local
  version : latest
  language: typescript
  cdktn   : 0.25.1

[2026-12-07T07:15:17.372] [INFO] default - Found pre-built provider.
Adding package @cdktn/provider-local @ 15.0.0
[2026-12-07T07:15:17.380] [INFO] default - Installing package @cdktn/provider-local @ 15.0.0 using npm.
[2026-12-07T07:15:18.039] [INFO] default - Package installed.
```

`cdktn` confirmed that npm has `@cdktn/provider-local`, a prebuilt package for the `local` provider, and installed it into the project. For a provider without a prebuilt package, `cdktn` generates the code from the schema. [`cdktn provider add`: add a provider](../providers/add.md) explains the difference.

**`cdktn provider add` removes `devDependencies` from `node_modules`.** `cdktn` runs with `NODE_ENV` set to `production`, so the `npm install` it calls removes the development dependencies. `tsx`, `jest`, and `typescript` disappear, and `npm run test` fails with `jest: not found`. `cdktn synth` still works because `npx tsx` fetches `tsx` again. If `tsx` is not in the `npx` cache, a warning that it was fetched appears on an `[ERROR]` line. Running `npm install` after `provider add` brings back the `devDependencies`. If you run `NODE_ENV=development cdktn provider add local`, they are not removed.

Rewrite `main.ts` into a stack that creates one `local_file` resource.

```ts
import { Construct } from "constructs";
import { App, TerraformOutput, TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

class MyStack extends TerraformStack {
  constructor(scope: Construct, id: string) {
    super(scope, id);

    new LocalProvider(this, "local");

    const greeting = new File(this, "greeting", {
      filename: "greeting.txt",
      content: "Hello, CDK Terrain!\n",
    });

    new TerraformOutput(this, "path", { value: greeting.filename });
  }
}

const app = new App();
new MyStack(app, "hello");
app.synth();
```

A provider package keeps a separate file for each resource and data source. The `local_file` resource is the `File` class in `@cdktn/provider-local/lib/file`, and the provider itself is the `LocalProvider` class in `lib/provider`. Every class takes `(scope, id, config)` in its constructor. For `scope`, pass `this`, which stands for the stack the resource belongs to. `id` is a name that is unique within this stack. `TerraformOutput` defines a Terraform output value.

Run it.

```console
$ cdktn synth

Generated Terraform code for the stacks: hello
```

`cdktn synth` runs the command written in `app` in `cdktf.json`. The `app.synth()` at the end of `main.ts` writes the Terraform configuration to `cdktf.out/`.

```console
$ ls cdktf.out cdktf.out/stacks/hello
cdktf.out:
manifest.json  stacks

cdktf.out/stacks/hello:
cdk.tf.json  settings.tf.json  settings.tofu.json
```

`manifest.json` is the catalog of the whole application. It records the names and locations of the stacks and their dependencies. The per-stack directory `stacks/hello/` holds `cdk.tf.json`, which is the main body of the configuration you hand to Terraform or OpenTofu. `settings.tf.json` and `settings.tofu.json` are the `required_version` constraints built from `targetVersions` in `cdktf.json`; Terraform reads the former and OpenTofu reads the latter.

```console
$ cat cdktf.out/stacks/hello/cdk.tf.json
{
  "//": {
    "metadata": {
      "backend": "local",
      "stackName": "hello",
      "version": "0.25.1"
    },
    "outputs": {
      "hello": {
        "path": "path"
      }
    }
  },
  "output": {
    "path": {
      "value": "${local_file.greeting.filename}"
    }
  },
  "provider": {
    "local": [
      {}
    ]
  },
  "resource": {
    "local_file": {
      "greeting": {
        "//": {
          "metadata": {
            "path": "hello/greeting",
            "uniqueId": "greeting"
          }
        },
        "content": "Hello, CDK Terrain!\n",
        "filename": "greeting.txt"
      }
    }
  },
  "terraform": {
    "backend": {
      "local": {
        "path": "/home/alice/hello/terraform.hello.tfstate"
      }
    },
    "required_providers": {
      "local": {
        "source": "hashicorp/local",
        "version": "2.9.1"
      }
    }
  }
}
```

The `local_file` resource `greeting` is under `resource`, `path` is under `output`, `local` is under `provider`, and `required_providers` and the place where state is kept (`backend`) are under `terraform`. The `"//"` key is a comment that Terraform ignores. It holds the path and the unique ID of the original construct (`path` and `uniqueId`) that `cdktn` wrote.

The `greeting.filename` in the code became the Terraform expression `${local_file.greeting.filename}` in the JSON. When you pass an attribute of a resource to another resource or to an output, what gets written is a Terraform expression, not the value itself. [Resources and data sources](../code/resources.md) explains this mechanism.
