# Using `mise` in GitHub Actions

CI config usually states the tool version a second time: `node-version: 24` in the workflow, and `node = "24"` in your local `mise.toml`. It is easy to bump only one of them and find that CI has been running on an older version. If CI reads `mise.toml` too, there is only one place to write the version.

## Writing a workflow

GitHub Actions has an official action, `jdx/mise-action`. It installs mise and then installs the tools written in the `mise.toml` of the checked-out repository.

```yaml
name: ci

on:
  pull_request:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: jdx/mise-action@v5
      - run: mise run test
```

`mise run test` is the task that you defined in [`mise run`: run a task](../basics/run.md). The same command that you run locally runs in CI. In CI, you do not need shell integration, because `mise run` and `mise exec` set up the tools and environment variables.

By default, `mise-action` caches the installed tools, adds the shim directory to `PATH`, and passes the environment variables from `[env]` to later steps.

## Generating a workflow

`mise generate github-action` prints a workflow template. Run it inside a Git repository.

```console
$ mise generate github-action --task=test
name: ci

on:
  workflow_dispatch:
  pull_request:
  push:
    tags: ["*"]
    branches: ["main"]

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  ci:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@v7
      - uses: jdx/mise-action@v5
      - run: mise run test

```

With `--write`, it is saved to `.github/workflows/ci.yml`. If you omit `--task`, the workflow runs a task named `ci`. Before you commit it, review the triggers and the action versions.

## Pinning with a lockfile

A CI runner starts from a clean state every time. If `mise.toml` says only `node = "24"`, the runner picks that day's latest 24.x on every run. A test that passed yesterday can fail today even though you changed nothing.

If you commit a lockfile, every run installs the same versions. Create it so that it includes the runner's platform.

```console
$ mise lock --platform linux-x64,macos-arm64
```

If the repository has a `mise.lock`, `mise-action` runs `mise install --locked` automatically. If any tool has no record in the lockfile, the installation fails.

To pin the version of mise itself too, specify it in the action's `version`.

```yaml
      - uses: jdx/mise-action@v5
        with:
          version: 2026.11.14
```

## In CI, config is trusted

mise decides that it is running in CI from environment variables such as `CI`, and treats every config file as trusted. You do not need to run `mise trust`. Even where it would ask for confirmation, it proceeds as if the answer to every prompt were yes.

For that reason, in situations where a `mise.toml` and tasks written by someone else run, such as a pull request from a fork, limit the secrets and permissions that you give the workflow. This is not specific to mise; it is a general precaution when CI runs other people's code.

## GitHub API limits

The `github:` and `aqua` backends get the list of versions from GitHub's API. The unauthenticated API has a rate limit, and CI can easily exceed it. `mise-action` passes the workflow's token to mise while the tools are installed, so this is usually not a problem. If you run `mise install` or `mise use` in a later step, pass `GITHUB_TOKEN` to that step.

```yaml
      - run: mise install
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

With a lockfile, mise does not fetch the list of versions, so the API calls themselves decrease.

## Other CI systems

In GitLab CI and similar systems, install mise with the install script first, and then run `mise install` and `mise run`. You can also use the official Docker image as the job image. See the next page, [Using `mise` in Docker images](docker.md).

If you also want people who have not installed mise to run the same steps, in addition to your machine and CI, you can create a wrapper script (`bin/mise`) with `mise generate install-script --localize --write`, which downloads a fixed version of mise the first time it runs, and commit it.
