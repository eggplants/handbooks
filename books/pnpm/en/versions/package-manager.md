# `devEngines.packageManager`: pin the `pnpm` version

The `package.json` that `pnpm init` creates has the pnpm version written in it from the start ([`pnpm add`: add a dependency](../basics/add.md)).

```json
  "devEngines": {
    "packageManager": {
      "name": "pnpm",
      "version": "12.23.0",
      "onFail": "download"
    }
  },
  "packageManager": "pnpm@12.23.0",
```

`devEngines.packageManager` is the pin that pnpm reads, and `version` can also be a range (`">=12.0.0 <13.0.0"`). `packageManager` is the field that Corepack reads, and it can hold only an exact version. pnpm writes both and reads both.

`onFail: "download"` means that when the version of the pnpm you ran does not match the pin, pnpm downloads the pinned version and hands the command over to it.

## Switching to the pinned version

Here pnpm 12.23.0 runs in a project whose pin was rewritten to 12.22.0.

```console
$ grep -A6 devEngines package.json
  "devEngines": {
    "packageManager": {
      "name": "pnpm",
      "version": "12.22.0",
      "onFail": "download"
    }
  },
$ pnpm --version
12.22.0
$ pnpm install
Already up to date
Done in 4ms using pnpm v12.22.0
```

By the time `pnpm --version` runs, pnpm has already downloaded 12.22.0 and switched to it. Nothing tells you that it switched, so check which version ran with the `Done in ... using pnpm v12.22.0` line or with `pnpm --version`. The chosen version is recorded in the first document of the lockfile (`packageManagerDependencies`) ([Reading `pnpm-lock.yaml`](../deps/lockfile.md)).

To ignore the pin and use the pnpm you are running for just one command, put `pnpm with current` in front. `pnpm with <version>` runs the command once with that version.

```console
$ pnpm with current --version
12.23.0
```

## Raising the pin

If you run `pnpm self-update` inside a project, it updates pnpm and also rewrites the pin in `package.json`. In a workspace, the root `package.json` is rewritten.

```console
$ pnpm self-update
$ pnpm self-update 12.23.0
```

Without a version, it moves to the version of the `latest` tag, except that it does not choose a version that was published less than `minimumReleaseAge` ago. In the environment used for the examples in this book (7 days), it moved to 12.23.0, which meets the 7-day minimum, instead of the `latest` 12.25.1.

`pnpm update` and `pnpm outdated` also treat the pinned pnpm as one of the dependencies. In `pnpm outdated` it appears as `pnpm (dev)` ([`pnpm outdated`: find dependencies with newer versions](../inspect/outdated.md)).

## Changing what happens on a mismatch

The value of `onFail` decides what happens when the versions do not match. To change it without rewriting `package.json`, use the `pmOnFail` setting or `--pm-on-fail`.

| Value | When the versions do not match |
|---|---|
| `download` | Downloads and uses the pinned version (default) |
| `error` | Stops with an error |
| `warn` | Prints a warning and continues with the running pnpm |
| `ignore` | Does not check |

If you manage the pnpm version with another tool such as mise or Volta, set `pmOnFail: ignore` in the global settings.

```console
$ pnpm config set --global pm-on-fail ignore
```

## Pinning other package managers

pnpm 12 handles npm, Yarn, and Bun with the same mechanism. `pnpm add yarn@4` does not add a Yarn package as a dependency; it records Yarn 4 as the project's package manager in `package.json`. If you want the npm package `yarn` as a dependency, add `npm:`, as in `pnpm add yarn@npm:yarn@1.22.22`.
