# `cdktn provider list` / `cdktn provider upgrade`

To know which providers a project has, you have to look at both `package.json` and `cdktf.json`. Prebuilt packages are written in the dependencies of `package.json`, and locally generated providers are written in `terraformProviders` in `cdktf.json`. `cdktn provider list` puts the two together in one table.

## `cdktn provider list`: see which providers are installed

```console
$ cd ~/providers-demo
$ cdktn provider list
┌───────────────┬──────────────────┬───────┬─────────┬────────────┬────────────────────────┬─────────────────┐
│ Provider Name │ Provider Version │ CDKTF │ CDKTN   │ Constraint │ Package Name           │ Package Version │
├───────────────┼──────────────────┼───────┼─────────┼────────────┼────────────────────────┼─────────────────┤
│ time          │ 0.9.1            │       │         │ 0.9.1      │                        │                 │
├───────────────┼──────────────────┼───────┼─────────┼────────────┼────────────────────────┼─────────────────┤
│ archive       │ 2.8.1            │       │         │ ~> 2.8     │                        │                 │
├───────────────┼──────────────────┼───────┼─────────┼────────────┼────────────────────────┼─────────────────┤
│ local         │ 2.9.1            │       │ ^0.25.0 │            │ @cdktn/provider-local  │ 15.0.0          │
├───────────────┼──────────────────┼───────┼─────────┼────────────┼────────────────────────┼─────────────────┤
│ null          │ 3.3.2            │       │ ^0.25.0 │            │ @cdktn/provider-null   │ 16.0.0          │
├───────────────┼──────────────────┼───────┼─────────┼────────────┼────────────────────────┼─────────────────┤
│ random        │ 3.9.1            │       │ ^0.25.0 │            │ @cdktn/provider-random │ 16.0.0          │
└───────────────┴──────────────────┴───────┴─────────┴────────────┴────────────────────────┴─────────────────┘
```

The columns mean the following.

| Column | Contents |
|---|---|
| `Provider Name` | The name of the provider |
| `Provider Version` | The version of the provider itself |
| `CDKTF`, `CDKTN` | The ranges of `cdktf` and `cdktn` versions that a prebuilt package requires as peer dependencies |
| `Constraint` | The version constraint of a locally generated provider, as written in `cdktf.json` |
| `Package Name`, `Package Version` | The name and version of the prebuilt package |

A row for a prebuilt package has `Package Name` and `CDKTN`, and a row for a locally generated provider has `Constraint`.

With `--json`, the output is JSON that a script can read. `local` holds the locally generated providers, and `prebuilt` holds the prebuilt packages.

```console
$ cdktn provider list --json | jq -c '.prebuilt[] | {providerName, providerVersion, packageVersion}'
{"providerName":"local","providerVersion":"2.9.1","packageVersion":"15.0.0"}
{"providerName":"null","providerVersion":"3.3.2","packageVersion":"16.0.0"}
{"providerName":"random","providerVersion":"3.9.1","packageVersion":"16.0.0"}
```

## `cdktn provider upgrade`: update a provider

To move a provider to a newer version, pass its name to `cdktn provider upgrade`. How it upgrades depends on how the provider was installed.

For a prebuilt package, it reinstalls the latest package that fits the conditions. If it is already the latest, it says so and does nothing.

```console
$ cdktn provider upgrade random
Upgrading random...
[2026-12-07T07:17:06.721] [INFO] default - Checking if random is installed...
The latest version of @cdktn/provider-random is already installed: 16.0.0
```

For a locally generated provider, it removes the constraint from `cdktf.json` and regenerates the bindings with the latest version.

```console
$ cdktn provider upgrade time
Upgrading time...
[2026-12-07T07:17:08.971] [INFO] default - Checking if time is installed...
1 local provider has been updated. Running cdktn get to update...
$ jq .terraformProviders cdktf.json
[
  "hashicorp/archive@~> 2.8",
  "hashicorp/time"
]
```

The version constraint disappeared from the `time` entry. To keep a constraint, specify the constraint to upgrade to.

```console
$ cdktn provider upgrade "time@~>0.12"
Upgrading time...
[2026-12-07T07:17:12.477] [INFO] default - Checking if time is installed...
1 local provider has been updated. Running cdktn get to update...
$ jq .terraformProviders cdktf.json
[
  "hashicorp/archive@~> 2.8",
  "hashicorp/time@~>0.12"
]
```

If you specify a provider that is not installed, you get an error that tells you to use `cdktn provider add`.

```console
$ cdktn provider upgrade aws
Upgrading aws...
[2026-12-07T07:17:15.535] [INFO] default - Checking if aws is installed...
Usage Error: Trying to upgrade aws but it is not installed, please use "cdktn provider add aws" to add it.
```
