# Using `pnpm` in GitHub Actions

To use pnpm in a GitHub Actions job, you install pnpm and Node.js, install the dependencies exactly as the lockfile says, and run the tests. `pnpm/setup`, which the pnpm team maintains, does these three things in one step.

```yaml
# .github/workflows/test.yml
name: test
on:
  push:
  pull_request:
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: pnpm/setup@v3
        with:
          cache: true
      - run: pnpm test
```

`pnpm/setup` does the following.

- It installs pnpm. It reads the version from `devEngines.packageManager` or `packageManager` in `package.json`, so you do not have to write the version in the workflow.
- It installs Node.js. It reads the version from `devEngines.runtime`, `.node-version`, or `.nvmrc`. If none of them exists, pass it as an input, as in `runtime: node@24`. You do not need `actions/setup-node`.
- It runs `pnpm install`. GitHub Actions sets the environment variable `CI`, so the step fails if the lockfile disagrees with `package.json` ([`pnpm install`: install from the lockfile](../basics/install.md)).
- With `cache: true`, it caches the store, using the hash of the lockfile as the key.

To make it fail when there is no lockfile too, pass `require-lockfile: true`. Without it, in a repository that has no lockfile, `pnpm install` creates one and succeeds.

## Testing only the projects that changed

In a workspace pull request, it is often enough to test only the projects you changed and the projects that depend on them. `--filter "...[<ref>]"` selects the projects with changes since that ref and the projects that depend on them ([`--filter` / `-r`: select the target projects](../workspace/filter.md)). The commit to compare against must be available locally, so fetch the history with `actions/checkout`.

```yaml
    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 0
      - uses: pnpm/setup@v3
        with:
          cache: true
      - run: pnpm --filter "...[origin/${{ github.base_ref }}]" test
```

## A job that checks for vulnerabilities

`pnpm audit` exits with code 1 when there is an advisory, so it can fail the job as it is. There is no need to install dependencies, so set `install: false`.

```yaml
  audit:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: pnpm/setup@v3
        with:
          install: false
      - run: pnpm audit --audit-level high
```

## The release age and build scripts

In CI too, the versions in the lockfile are checked again against `minimumReleaseAge` and `trustPolicy`, and the installation fails if a dependency has a build script that you have not allowed ([Protecting yourself from dependencies](../security/README.md)). To avoid seeing a failure for the first time in CI, commit `pnpm-workspace.yaml` including `allowBuilds`.

The settings for when you need a registry token are collected in [`.npmrc`: registries and authentication](../config/npmrc.md).
