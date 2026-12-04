# `pnpm outdated`: find dependencies with newer versions

Before you update dependencies, you want to know which ones have newer versions. `pnpm outdated` makes a table of the direct dependencies for which the registry has a version newer than the one in the lockfile.

```console
$ pnpm outdated
┌─────────┬─────────┬────────┐
│ Package │ Current │ Latest │
├─────────┼─────────┼────────┤
│ chalk   │ 4.1.0   │ 6.0.1  │
└─────────┴─────────┴────────┘
```

`Current` is the installed version, and `Latest` is the version of the `latest` tag. With `--long`, a column with the package URL is added.

```console
$ pnpm outdated --long
┌─────────┬─────────┬────────┬───────────────────────────────────────┐
│ Package │ Current │ Latest │ Details                               │
├─────────┼─────────┼────────┼───────────────────────────────────────┤
│ chalk   │ 4.1.0   │ 6.0.1  │ https://github.com/chalk/chalk#readme │
└─────────┴─────────┴────────┴───────────────────────────────────────┘
```

## `--compatible`: look only at newer versions within the range

`latest` can be a different major version. If you want to know only what can be updated within the range in `package.json`, add `--compatible`. The range for `chalk` is `^4.1.0`, so the `Latest` column shows 4.1.2, the newest version within the range.

```console
$ pnpm outdated --compatible
┌─────────┬─────────┬────────┐
│ Package │ Current │ Latest │
├─────────┼─────────┼────────┤
│ chalk   │ 4.1.0   │ 4.1.2  │
└─────────┴─────────┴────────┘
```

What appears in this table is updated by `pnpm update`. What appears only in the table without `--compatible` has to be updated with `pnpm update --latest` ([`pnpm update`: update dependencies](../deps/update.md)).

## Using it in CI

`pnpm outdated` exits with code 1 if even one dependency is outdated. If another tool will process the result, use `--format json` (`--json`) to get JSON.

```console
$ pnpm outdated --format json
{
  "chalk": {
    "current": "4.1.0",
    "latest": "6.0.1",
    "wanted": "4.1.0",
    "isDeprecated": false,
    "dependencyType": "dependencies"
  }
}
```

| Option | Description |
|---|---|
| `--compatible` | Shows only newer versions within the range in `package.json` |
| `--long` | Adds a URL column |
| `--format <format>` | `table` (default), `list`, `json` |
| `--prod`, `-P` / `--dev`, `-D` | Checks only `dependencies` and the like / only `devDependencies` |
| `--global`, `-g` | Checks globally installed packages |

## Freshly published versions do not appear

`pnpm outdated` does not consider versions that were published less than `minimumReleaseAge` ago. The environment used for the examples in this book sets it to 7 days. In a project with `@types/node` 26.6.9 in `devDependencies`, `Latest` shows 26.6.10, which came out more than 7 days ago. If you remove the limit with `--minimum-release-age 0`, 26.6.11, which came out 6 days ago, becomes a candidate too.

```console
$ pnpm outdated
┌───────────────────┬─────────┬─────────┐
│ Package           │ Current │ Latest  │
├───────────────────┼─────────┼─────────┤
│ @types/node (dev) │ 26.6.9  │ 26.6.10 │
├───────────────────┼─────────┼─────────┤
│ chalk             │ 4.1.0   │ 6.0.1   │
└───────────────────┴─────────┴─────────┘
$ pnpm outdated --minimum-release-age 0
┌───────────────────┬─────────┬─────────┐
│ Package           │ Current │ Latest  │
├───────────────────┼─────────┼─────────┤
│ @types/node (dev) │ 26.6.9  │ 26.6.11 │
├───────────────────┼─────────┼─────────┤
│ pnpm (dev)        │ 12.23.0 │ 12.25.1 │
├───────────────────┼─────────┼─────────┤
│ chalk             │ 4.1.0   │ 6.0.1   │
└───────────────────┴─────────┴─────────┘
```

The second table also lists `pnpm`. `pnpm outdated` treats the pnpm version pinned in `devEngines.packageManager` in `package.json` as one of the dependencies as well ([`devEngines.packageManager`: pin the `pnpm` version](../versions/package-manager.md)).
