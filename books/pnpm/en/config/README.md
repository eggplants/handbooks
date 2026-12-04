# Where settings live

You followed an article from the pnpm 10 days and wrote `node-linker=hoisted` in `.npmrc`, yet `node_modules` does not become flat. The reason is that settings moved to different places in pnpm 11. pnpm 12 does not read `node-linker` or `save-exact` in a project's `.npmrc`, and it prints no warning either.

```console
$ cat .npmrc
save-exact=true
node-linker=hoisted
@acme:registry=https://npm.example.com/
//npm.example.com/:_authToken=${NPM_TOKEN}
$ pnpm config get saveExact
undefined
$ pnpm config get nodeLinker
undefined
```

Settings in pnpm 12 fall into two groups by content.

| Kind | Where | How to write them |
|---|---|---|
| Registry authentication and certificates | `.npmrc`, `auth.ini`, `~/.npmrc` | The same INI format as npm (`//npm.example.com/:_authToken=...`) |
| Everything else | The project's `pnpm-workspace.yaml`, the global `config.yaml` | YAML, with camelCase keys (`nodeLinker: hoisted`) |

Authentication is kept separate so that secrets such as tokens are not committed to the repository. The `pnpm` field in `package.json` is no longer read either (a warning appears if one is present).

## Precedence

When you write the same setting in several places, the earlier one in the following order wins.

![Command-line options take precedence, then environment variables, then the project's pnpm-workspace.yaml, then the global config.yaml](../images/config-layers.svg)

1. Command-line options (`--save-exact`, `--config.save-exact=true`)
2. The environment variable `PNPM_CONFIG_<name>` (`PNPM_CONFIG_SAVE_EXACT=true`)
3. The project's `pnpm-workspace.yaml`
4. The global `config.yaml` (`~/.config/pnpm/config.yaml` on Linux)
5. Default values

```console
$ pnpm config get minimumReleaseAge
2880
$ PNPM_CONFIG_MINIMUM_RELEASE_AGE=60 pnpm config get minimumReleaseAge
60
$ pnpm config get --global minimumReleaseAge
10080
```

In this example, the global `config.yaml` says 10080 and the project's `pnpm-workspace.yaml` says 2880. The project value wins, and an environment variable beats it. With `--global`, you see only the global value.

**pnpm does not read npm's `npm_config_*` environment variables.** If your CI or shell configuration sets something like `npm_config_registry`, change it to `pnpm_config_registry` (`PNPM_CONFIG_REGISTRY` also works).

## Settings that only the project can hold

Settings that decide the shape of `node_modules` (such as `nodeLinker`, `hoistPattern`, and `publicHoistPattern`) and settings that decide the shape of the workspace can be written only in the project's `pnpm-workspace.yaml`. This makes the installation come out the same on every machine. Conversely, settings that may differ from machine to machine, such as the location of the store (`storeDir`) and network settings, can go in the global `config.yaml`.

When you move from pnpm 10, you need to move the settings in `.npmrc` and in the `pnpm` field of `package.json` into `pnpm-workspace.yaml`. The steps are in [Moving from `npm`](../recipes/from-npm.md) and in pnpm's official migration guide (<https://pnpm.io/migration>).
