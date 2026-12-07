# `cdktn provider add`: add a provider

To add a provider, pass its name to `cdktn provider add`. Write the name alone, as in `random`, or in the form `namespace/name`, as in `kreuzwerker/docker`. If you omit the namespace, it is `hashicorp`. You can pass several providers at once.

```console
$ cd ~
$ mkdir providers-demo
$ cd providers-demo
$ cdktn init --template=typescript --local --project-name=providers-demo --project-description="provider examples" --target=opentofu --enable-crash-reporting=false --enable-usage-telemetry=false --providers local --from-terraform-project=no
[2026-12-07T07:16:44.521] [INFO] default - Package installed.
$ cdktn provider add random
[2026-12-07T07:16:46.533] [INFO] default - Checking whether pre-built provider exists for the following constraints:
  provider: random
  version : latest
  language: typescript
  cdktn   : 0.25.1

[2026-12-07T07:16:47.717] [INFO] default - Found pre-built provider.
Adding package @cdktn/provider-random @ 16.0.0
[2026-12-07T07:16:47.725] [INFO] default - Installing package @cdktn/provider-random @ 16.0.0 using npm.
[2026-12-07T07:16:48.457] [INFO] default - Package installed.
```

As the log shows, `cdktn provider add` first checks whether a prebuilt package exists. It found `@cdktn/provider-random` and installed it into the project with npm. The package version `16.0.0` is a different number from the version of the provider itself (3.9.1 for `random`). In the project's `package.json`, the package version is written without a range specifier (like `"15.0.0"`).

**`cdktn provider add` removes `devDependencies` from `node_modules`.** `cdktn` runs with `NODE_ENV` set to `production`, so the `npm install` it calls removes `typescript`, `jest`, and `tsx`. Running `npm install` after `provider add` brings them back. The template of `cdktn init` installs the dependencies with `NODE_ENV=development`, so this problem does not occur in `init`.

## Specify a version

Write a provider version constraint after `@`. The `>` in a constraint is interpreted by the shell as a redirect, so quote it.

```console
$ cdktn provider add "null@~>3.2"

[2026-12-07T07:16:51.587] [INFO] default - Found pre-built provider.
Adding package @cdktn/provider-null @ 16.0.0
[2026-12-07T07:16:51.594] [INFO] default - Installing package @cdktn/provider-null @ 16.0.0 using npm.
[2026-12-07T07:16:52.330] [INFO] default - Package installed.
```

The constraint applies to the version of the `null` provider itself. `cdktn` looks for prebuilt packages that contain a provider that satisfies the constraint and installs the latest one it finds.

When no prebuilt package exists for the version you specify, it generates the bindings locally. Try specifying version 0.9.1 of `time`.

```console
$ cdktn provider add "time@0.9.1"
[2026-12-07T07:16:54.262] [INFO] default - Checking whether pre-built provider exists for the following constraints:
  provider: time
  version : 0.9.1
  language: typescript
  cdktn   : 0.25.1

[2026-12-07T07:16:55.484] [INFO] default - Pre-built provider does not exist for the given constraints.
[2026-12-07T07:16:55.485] [INFO] default - Adding local provider registry.opentofu.org/hashicorp/time with version constraint 0.9.1 to cdktf.json
Local providers have been updated. Running cdktn get to update...

Generated typescript constructs in the output directory: .gen
```

It printed `Pre-built provider does not exist for the given constraints.`, wrote the provider to `cdktf.json`, and ran `cdktn get`. Locally generated bindings are placed in a different location from prebuilt packages.

```console
$ jq .terraformProviders cdktf.json
[
  "hashicorp/time@0.9.1"
]
$ ls .gen/providers
time
```

## `--force-local`: generate even when a prebuilt package exists

For each version of a prebuilt package, the version of the provider it contains is fixed. To use a newer provider version without waiting for the package to be updated, pass `--force-local` and generate the bindings locally.

```console
$ cdktn provider add --force-local archive
[2026-12-07T07:16:58.640] [INFO] default - Adding local provider registry.opentofu.org/hashicorp/archive with version constraint undefined to cdktf.json
Local providers have been updated. Running cdktn get to update...

Generated typescript constructs in the output directory: .gen
$ jq .terraformProviders cdktf.json
[
  "hashicorp/time@0.9.1",
  "hashicorp/archive@~> 2.8"
]
```

You specified no version, yet `archive` gets a constraint such as `~> 2.8`, because `cdktn` builds the constraint from the latest version at the time and drops the patch number at the end. The generated code goes to `.gen/providers/archive/`, and the application imports it by relative path. A prebuilt package is imported by its package name.

```ts
import { DataArchiveFile } from "./.gen/providers/archive/data-archive-file"; // when generated locally
import { Pet } from "@cdktn/provider-random/lib/pet"; // when using a prebuilt package
```

## The registry depends on `targetVersions`

When it builds local bindings, `cdktn` fetches the provider's schema from a registry. In a project whose `targetVersions` lists only OpenTofu, it uses the OpenTofu registry (`registry.opentofu.org`). Otherwise, it uses the Terraform registry (`registry.terraform.io`). `providers-demo` was created with `--target=opentofu`, so `cdktn get` fetches from the OpenTofu registry.
