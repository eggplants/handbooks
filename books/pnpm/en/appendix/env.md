# Environment variables reference

## Environment variables that `pnpm` reads

| Variable | Description |
|---|---|
| `PNPM_CONFIG_<name>`, `pnpm_config_<name>` | The value of a setting. Append the setting's name in upper-case snake_case, as in `PNPM_CONFIG_MINIMUM_RELEASE_AGE=60`. It takes precedence over `pnpm-workspace.yaml` ([Where settings live](../config/README.md)) |
| `PNPM_HOME` | pnpm's home directory. Global packages, the `bin` directory that holds their commands, and the default store go here |
| `PNPM_CONFIG_HOME` | The directory that holds the global `config.yaml` and `auth.ini` |
| `XDG_CONFIG_HOME`, `XDG_DATA_HOME`, `XDG_CACHE_HOME`, `XDG_STATE_HOME` | The base directories for where configuration, data, cache, and state are kept |
| `CI` | Makes pnpm detect that it is running on CI. If a lockfile exists, `--frozen-lockfile` becomes the default. `CI=false` turns the detection off ([`pnpm install`: install from the lockfile](../basics/install.md)) |
| `NO_COLOR` | If set to a non-empty value, pnpm does not color its output |
| `PNPM_SHIM_BYPASS` | If set to `1`, the global `node` and others ignore the project's pin ([`devEngines.runtime`: pin the Node.js version](../versions/runtime.md)) |
| `npm_config_userconfig` | The location of the user's `.npmrc` from which authentication settings are read. One of the few `npm_config_*` variables that pnpm reads |

**pnpm reads almost none of the `npm_config_*` variables, such as `npm_config_registry`.** The only ones it reads are `npm_config_userconfig` above, `NPM_CONFIG_WORKSPACE_DIR`, which decides the workspace location, and per-URL authentication such as `npm_config_//registry.example.com/:_authToken`. Rewrite the rest as `pnpm_config_*`.

## Environment variables that the install script reads

| Variable | Description |
|---|---|
| `PNPM_VERSION` | The pnpm version to install |
| `PNPM_NO_MODIFY_PATH` | If set to `1`, does not modify the shell's configuration file ([Installing `pnpm`](../intro/install.md)) |

## Environment variables that `pnpm` passes to scripts

| Variable | Description |
|---|---|
| `npm_package_name`, `npm_package_version` | `name` and `version` in `package.json` |
| `npm_lifecycle_event` | The name of the running script |
| `npm_lifecycle_script` | The command of the running script |
| `npm_package_json` | The path to `package.json` |
| `npm_execpath` | The path to the running pnpm |
| `INIT_CWD` | The directory where pnpm was started |
| `PNPM_SCRIPT_SRC_DIR` | The directory of the package that has the script |
| `PNPM_PACKAGE_NAME` | The project's name, passed to commands run by `pnpm exec` ([`pnpm exec`: run a dependency's command](../run/exec.md)) |

The variables passed to scripts are covered in more detail in [Lifecycle scripts](../run/lifecycle.md).
