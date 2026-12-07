# `--local` / `--target`: choose where state lives and which engine runs the project

The two options of `cdktn init` are easy to overlook right after you create the project, but changing them later means editing several files. They decide where state is saved and which CLI the project runs.

## `--local`: keep state in the project directory

Terraform and OpenTofu save a record of the resources they created as state, and use it as a clue when they make a plan on the next run. Where it is saved is decided by the `backend` in the `terraform` block of the configuration.

With `--local`, state is saved in a file named `terraform.<stack name>.tfstate` in the project directory. You can check it in the `backend` of the synthesized configuration.

```console
$ cd ~/hello
$ jq .terraform.backend cdktf.out/stacks/hello/cdk.tf.json
{
  "local": {
    "path": "/home/alice/hello/terraform.hello.tfstate"
  }
}
```

If you run `cdktn init` on a terminal without `--local`, it asks `Do you want to continue with Terraform Cloud remote state management?`. If you choose `Y`, it opens a browser, logs in to HCP Terraform (formerly Terraform Cloud), and has you choose an organization and a workspace. The `main.ts` then gets code like the following, which uses `cdktn`'s `CloudBackend`. This book does not use an HCP Terraform account, so it did not run this procedure. The behavior described up to here, and the code below, were confirmed by reading the `cdktn` source.

```ts
const stack = new MyStack(app, "hello");
new CloudBackend(stack, {
  hostname: "app.terraform.io",
  organization: "acme",
  workspaces: new NamedCloudWorkspace("hello"),
});
```

State kept locally can be updated only from the one machine that holds the file. To share it in a team, add a backend to `main.ts` and replace the `backend` in the `terraform` block. [Backends and sharing state](../code/backends.md) explains how to write it.

## `--target`: choose the CLI the project runs

`--target` decides whether the project runs on Terraform or OpenTofu. The values are `terraform`, `opentofu`, and `both`, and they are written to `targetVersions` in `cdktf.json`.

```console
$ cd ~
$ for t in terraform opentofu both; do mkdir -p tg-$t; (cd tg-$t && cdktn init --template=typescript --local --project-name=tg --project-description=x --target=$t --enable-crash-reporting=false --enable-usage-telemetry=false --providers local --from-terraform-project=no > /dev/null 2>&1; echo "== $t"; jq -c .targetVersions cdktf.json); done
== terraform
{"terraform":">=1.5.7"}
== opentofu
{"opentofu":">=1.6.0"}
== both
{"terraform":">=1.5.7","opentofu":">=1.6.0"}
```

The values of `targetVersions` are written as npm semver ranges. `cdktn` builds the `required_version` of the configuration from these ranges. `terraform` targets Terraform 1.5.7 and later, `opentofu` targets OpenTofu 1.6.0 and later, and `both` targets both.

`targetVersions` has another role. It is a clue for deciding which command `cdktn` calls. The command is decided in this order.

1. The `--binary` option
2. The environment variable `TERRAFORM_BINARY_NAME`
3. `tofu`, when `targetVersions` lists only OpenTofu
4. `terraform` otherwise

![The command to call is decided by checking `--binary`, the environment variable, and `targetVersions` in order; the first one that applies wins.](../images/binary-order.svg)

`hello` was created with `--target=opentofu`, so `cdktn` calls `tofu`. The `terraform:` line that `cdktn debug` prints is the version of the command that is called.

```console
$ cd ~/hello
$ cdktn debug
terraform: 1.13.10
$ cdktn --binary terraform debug
terraform: 1.17.2
```

In the output of `cdktn debug`, the label `terraform:` is also used when the engine is OpenTofu. [Switch between OpenTofu and Terraform](../recipes/engines.md) explains the details of how it is decided and how to switch later.
