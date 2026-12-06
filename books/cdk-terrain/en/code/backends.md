# Backends and sharing state

Where a stack's state is kept is decided by Terraform's `backend`. In `cdktn`, you place a backend class under the stack, one per stack. If you place none, the stack uses `LocalBackend` and keeps state in `terraform.<stack name>.tfstate` directly under the project.

## Backend classes

| Class | Where it saves |
|---|---|
| `LocalBackend` | A local file |
| `S3Backend` | Amazon S3 |
| `GcsBackend` | Google Cloud Storage |
| `AzurermBackend` | Azure Blob Storage |
| `CloudBackend`, `RemoteBackend` | HCP Terraform, Terraform Enterprise |
| `HttpBackend` | An HTTP endpoint |
| `ConsulBackend`, `PgBackend`, `CosBackend`, `OssBackend`, `SwiftBackend` | Their respective stores |

Every class takes the form `new XxxBackend(stack, { ... })`, and the settings correspond to the Terraform backend of the same name. The following example synthesizes a stack that has an S3 backend. It needs no cloud account, and we only check the synthesized `backend` configuration.

```ts
import { App, S3Backend, TerraformStack } from "cdktn";

const app = new App();
const stack = new TerraformStack(app, "s3");
new S3Backend(stack, {
  bucket: "acme-tfstate",
  key: "prod/s3.tfstate",
  region: "ap-northeast-1",
  encrypt: true,
});
app.synth();
```

```console
$ cdktn synth --app "npx tsx be3.ts" --output s3.out
Generated Terraform code for the stacks: s3
$ jq .terraform.backend s3.out/stacks/s3/cdk.tf.json
{
  "s3": {
    "bucket": "acme-tfstate",
    "encrypt": true,
    "key": "prod/s3.tfstate",
    "region": "ap-northeast-1"
  }
}
```

To actually keep state in S3, you need a bucket and usable credentials. This book did not run that procedure.

## Switch backends

If you rewrite the backend, the place where state is saved changes. Let's look at the procedure with an example that changes where `LocalBackend` saves. The stack before the switch has no backend and keeps its state in `terraform.be.tfstate`.

```ts
import { App, TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

const app = new App();
const stack = new TerraformStack(app, "be");
new LocalProvider(stack, "local");
new File(stack, "f", { filename: "be.txt", content: "backend\n" });
app.synth();
```

```console
$ cdktn deploy be --app "npx tsx be1.ts" --output be.out --auto-approve
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
```

Make the location explicit with `LocalBackend`.

```ts
import { App, LocalBackend, TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

const app = new App();
const stack = new TerraformStack(app, "be");
new LocalProvider(stack, "local");
new LocalBackend(stack, { path: "states/be.tfstate" });
new File(stack, "f", { filename: "be.txt", content: "backend\n" });
app.synth();
```

If you run `cdktn diff` as it is, `tofu init` detects the backend change and stops.

```console
$ cdktn diff be --app "npx tsx be2.ts" --output be.out
│ Error: Backend configuration changed
│
│ A change in the backend configuration has been detected, which may require
│ migrating existing state.
│
│ If you wish to attempt automatic migration of the state, use "tofu init
│ -migrate-state".
│ If you wish to store the current configuration with no changes to the
│ state, use "tofu init -reconfigure".
```

If you pass `--migrate-state`, `cdktn` runs `tofu init -migrate-state` and moves the state to the new location.

```console
$ cdktn diff be --app "npx tsx be2.ts" --output be.out --migrate-state
  Pre-existing state was found while migrating the previous "local" backend to the
  newly configured "local" backend. No existing state was found in the newly
  configured "local" backend. Do you want to copy this state to the new "local"
  backend? Enter "yes" to copy and "no" to start with an empty state.

  Enter a value:
be
be
Successfully configured the backend "local"! OpenTofu will automatically
use this backend unless the backend configuration changes.
be  Initializing provider plugins...
- Reusing previous version of hashicorp/local from the dependency lock file
be  - Using previously-installed hashicorp/local v2.9.1

OpenTofu has been successfully initialized!
```

**If you pass a relative path to `path` of `LocalBackend`, it is relative to the stack's directory.** Terraform uses `cdktf.out/stacks/be/` as its working directory, so `states/be.tfstate` is placed at `cdktf.out/stacks/be/states/be.tfstate`. To place it directly under the project, pass an absolute path.

```console
$ ls be.out/stacks/be/states
be.tfstate
```

## Share state between stacks

When one stack reads another stack's output, you use the `terraform_remote_state` data source. When there is a reference between stacks, `cdktn` creates it automatically ([`cdktn synth`: write the Terraform configuration](../synth/synth.md)). If you write it yourself, use the `TerraformRemoteState` class that matches the backend (`DataTerraformRemoteStateLocal` for a local one).
