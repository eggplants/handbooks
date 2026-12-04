# `workspace:`: depend on a workspace package

You want `@acme/cli` to use `@acme/greet`. Even though it is in the workspace, if you type `pnpm add @acme/greet`, pnpm goes looking for it on the npm registry.

```console
$ pnpm --filter @acme/cli add @acme/greet @acme/logger
Error: ERR_PNPM_PACKAGE_MANAGER_ADD_RESOLVE_LATEST

  × adding a new package
  ╰─▶ Failed to resolve the latest version of @acme/greet: Failed to fetch metadata from https://registry.npmjs.org/@acme%2Fgreet: HTTP status client error (404 Not Found)
```

`--filter @acme/cli` means to run the command in the `@acme/cli` project ([`--filter` / `-r`: select the target projects](filter.md)). Running `pnpm add` after you `cd` into `apps/cli` has the same effect.

To add a workspace package, add `--workspace`.

```console
$ pnpm --filter @acme/cli add --workspace @acme/greet @acme/logger
Already up to date

dependencies:
+ @acme/greet <- packages/greet  apps/cli
+ @acme/logger <- packages/logger  apps/cli

Done in 11ms using pnpm v12.23.0
$ cat apps/cli/package.json
{
  "name": "@acme/cli",
  "version": "1.0.0",
  "type": "module",
  "exports": "./index.js",
  "scripts": {
    "build": "echo building @acme/cli",
    "test": "echo testing @acme/cli"
  },
  "dependencies": {
    "@acme/greet": "workspace:*",
    "@acme/logger": "workspace:*"
  }
}
```

`package.json` got `workspace:*` instead of a version. `node_modules` gets symlinks to the directories inside the workspace.

```console
$ ls -l apps/cli/node_modules/@acme
total 0
lrwxrwxrwx 1 alice alice 26 Dec  3 00:50 greet -> ../../../../packages/greet
lrwxrwxrwx 1 alice alice 27 Dec  3 00:50 logger -> ../../../../packages/logger
```

If you edit `packages/greet`, `@acme/cli` sees the change immediately. You do not need to build or install again.

Instead of `--workspace`, you can also pass the package with `workspace:` attached, as in `"@acme/greet@workspace:*"`.

```console
$ pnpm --filter @acme/web add "@acme/greet@workspace:*"
Already up to date

dependencies:
+ @acme/greet <- packages/greet  apps/web

Done in 12ms using pnpm v12.23.0
```

## Writing `workspace:`

A dependency with `workspace:` resolves only to a package inside the workspace. Even if a package with the same name exists on the registry, pnpm does not use it, and if it is not found in the workspace, pnpm reports an error.

| Syntax | Meaning | Rewritten when publishing (for 1.5.0) |
|---|---|---|
| `workspace:*` | Any version | `1.5.0` |
| `workspace:^` | A `^` range | `^1.5.0` |
| `workspace:~` | A `~` range | `~1.5.0` |
| `workspace:^1.5.0` | The range written as is | `^1.5.0` |
| `workspace:../greet` | Specified by path | `1.5.0` |

When you create or publish a package with `pnpm pack` or `pnpm publish`, pnpm rewrites versions that carry `workspace:` into ordinary versions or ranges based on the workspace package's version at that time. People outside the workspace can install the published package as it is.

## Linking without writing `workspace:`

With `linkWorkspacePackages: true` in `pnpm-workspace.yaml`, even a dependency without `workspace:` is linked if a package inside the workspace satisfies its range. If none does, it is installed from the registry. Which of the two happens depends on the version numbers, so writing `workspace:` for workspace packages makes it clearer what gets installed.
