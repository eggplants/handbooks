# Basic usage

Most of what you do with pnpm on a given day takes three commands: `pnpm add`, which adds a dependency; `pnpm install`, which installs what the lockfile says; and `pnpm run`, which runs a script.

![pnpm add rewrites package.json and the lockfile, pnpm install builds node_modules from the lockfile, and pnpm run runs scripts on top of node_modules](../images/add-install-run.svg)

The three are easiest to remember by which files they change. `pnpm add` writes the dependency into `package.json`, records the version it chose in `pnpm-lock.yaml`, and rebuilds `node_modules` as well. `pnpm install` reads `package.json` and `pnpm-lock.yaml` and builds `node_modules`. `pnpm run` changes none of them: it adds `node_modules/.bin` to PATH and runs the script.

You commit `package.json` and `pnpm-lock.yaml` (and `pnpm-workspace.yaml`, if you have one) to the repository, but not `node_modules`. You can rebuild `node_modules` from those files at any time.

The examples in this chapter create a project called `hello` and add the dependency `debug` and `prettier`, which is used for formatting.
