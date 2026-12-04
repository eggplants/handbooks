# `pnpm run`: run a script

You run a command written in `scripts` in `package.json` with `pnpm run <name>`. The example project has `start`, which runs `src/index.js`; `format`, which formats with `prettier`; and `test`, which runs the tests.

```json
  "scripts": {
    "test": "node --test",
    "start": "node src/index.js",
    "format": "prettier --write src"
  },
```

If you run `pnpm run` without a name, it lists the scripts. Names that npm treats specially, such as `test` and `start`, are shown separately under `Lifecycle scripts`.

```console
$ pnpm run
Lifecycle scripts:
  test
    node --test
  start
    node src/index.js

Commands available via "pnpm run":
  format
    prettier --write src
```

You can leave out `run`. `pnpm format` is the same as `pnpm run format`.

```console
$ pnpm start
$ node src/index.js
hello from v24.22.2
$ pnpm format
$ prettier --write src
src/index.js 21ms
```

The first line of the output is printed by pnpm and shows the command it is about to run. `prettier` is not installed globally, but it works inside the script, because pnpm adds `node_modules/.bin` to the front of PATH when it runs a script.

**A script that has the same name as a pnpm command, like `pnpm install` or `pnpm update`, cannot be called without `run`.** `pnpm update` runs pnpm's own `update` command, so you call a script named `update` with `pnpm run update`.

## Passing arguments to a script

Arguments that follow the script name are appended as they are to the end of the script's command.

```console
$ pnpm format --check
$ prettier --write src --check
Checking formatting...
All matched files use Prettier code style!
```

**Unlike npm, pnpm does not strip `--`.** In npm you write `npm run format -- --check`, but if you write the same thing with pnpm, the `--` is passed to the script too. `prettier` treats the `--check` after `--` as a file name and fails.

```console
$ pnpm run format -- --check
$ prettier --write src -- --check
src/index.js 23ms (unchanged)
[error] No files matching the pattern were found: "--check".
[ELIFECYCLE] Command failed with exit code 2.
```

Everything after the script name belongs to the script, so put pnpm's own options before the script name (`pnpm --silent run format`).

## Checking `node_modules` before a script runs

Before it runs a script, `pnpm run` checks whether `node_modules` matches `package.json` and the lockfile, and if it is out of date, it runs `pnpm install` first. If you run `pnpm start` in a freshly cloned repository, the script runs after the installation finishes.

```console
$ pnpm start
✓ Lockfile passes supply-chain policies (verified 2m ago)
Lockfile is up to date, resolution step is skipped
Packages are hard linked from the content-addressable store to the virtual store.
  Content-addressable store is at: /home/alice/.local/share/pnpm/store/v11
  Virtual store is at:             node_modules/.pnpm
Packages: +3
+++
Progress: resolved 3, reused 3, downloaded 0, added 3, done

dependencies:
+ debug 4.4.3

devDependencies:
+ prettier 3.10.1

Done in 12ms using pnpm v12.23.0
$ node src/index.js
hello from v24.22.2
```

The `verifyDepsBeforeRun` setting changes this behavior. The default is `install`; `warn` only prints a warning, `error` fails, and `false` skips the check.

## Running a command that is not a script

If the name in `pnpm <name>` is neither a script nor a pnpm command, pnpm runs it as a command from `node_modules/.bin`.

```console
$ pnpm prettier --version
3.10.1
```

[`pnpm exec`: run a dependency's command](../run/exec.md) covers this in detail, and [Lifecycle scripts](../run/lifecycle.md) explains how scripts with a `pre` or `post` prefix are handled.
