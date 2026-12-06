# What is `cdktn`

`cdktn` is a command-line tool that generates Terraform and OpenTofu configuration from code written in TypeScript or Python and then applies it. The product is called CDK Terrain (CDKTN for short), and both the command and the library are named `cdktn`.

## A project that took over CDKTF

HashiCorp's CDK for Terraform (CDKTF) was deprecated, and its repository `hashicorp/terraform-cdk` was archived. CDKTN is a fork in which the community took over its code and commit history. Development continues under the [Open Construct Foundation](https://the-ocf.org) in [`open-constructs/cdk-terrain`](https://github.com/open-constructs/cdk-terrain). The license is MPL-2.0, the same as CDKTF.

The first release, 0.22.0, renamed the packages.

| CDKTF | CDKTN |
|---|---|
| `cdktf` | `cdktn` |
| `cdktf-cli` | `cdktn-cli` |
| `@cdktf/*` | `@cdktn/*` |

The configuration file `cdktf.json`, the `CDKTF_` prefix of environment variables, and the logical IDs of resources are still the CDKTF names. Because some inherited names remain, you will see `cdktn` commands read `cdktf.json` in this book. To move a CDKTF project, follow [Migrate from CDKTF](../recipes/migrate-from-cdktf.md).

## Two packages

CDKTN consists of two npm packages.

- `cdktn-cli`: the `cdktn` command. It creates projects, synthesizes, and applies.
- `cdktn`: the library your application uses. It provides the classes that represent stacks and resources.

Both are written in TypeScript. The library is also converted with jsii and distributed as packages for Python, Java, C#, and Go, so you can use the same classes from each language.

## Code becomes Terraform configuration

To see the idea, take an application that creates configuration files for three environments. The following `main.ts` loops over an array of environment names with `forEach` and creates three `local_file` resources. Only `prod` sets the number of replicas to 3.

```ts
import { Construct } from "constructs";
import { App, TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

class SampleStack extends TerraformStack {
  constructor(scope: Construct, id: string) {
    super(scope, id);

    new LocalProvider(this, "local");

    ["dev", "staging", "prod"].forEach((env) => {
      new File(this, `config-${env}`, {
        filename: `${env}.conf`,
        content: `env=${env}\nreplicas=${env === "prod" ? 3 : 1}\n`,
      });
    });
  }
}

const app = new App();
new SampleStack(app, "sample");
app.synth();
```

Running `cdktn synth` writes the Terraform configuration as JSON under `cdktf.out/`. Use `jq` to extract only the `local_file` resources.

```console
$ cdktn synth

⠸ Synthesizing
[2026-12-07T07:14:56.015] [ERROR] default - npm warn exec The following package was not found and will be installed: tsx@4.23.15
Generated Terraform code for the stacks: sample
$ jq '.resource.local_file | map_values({filename, content})' cdktf.out/stacks/sample/cdk.tf.json
{
  "config-dev": {
    "filename": "dev.conf",
    "content": "env=dev\nreplicas=1\n"
  },
  "config-prod": {
    "filename": "prod.conf",
    "content": "env=prod\nreplicas=3\n"
  },
  "config-staging": {
    "filename": "staging.conf",
    "content": "env=staging\nreplicas=1\n"
  }
}
```

The line that starts with `[ERROR]` is a warning from `npx` about fetching `tsx`. `cdktn` shows every line that the application writes to standard error as `[ERROR]`.

The loop and the conditional expression, written in TypeScript, became a configuration with three `local_file` resources. Terraform and OpenTofu can read this JSON as it is. Terraform or OpenTofu is what actually creates the resources, so providers and state management work with the Terraform ecosystem unchanged.
