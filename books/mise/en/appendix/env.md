# Environment variable reference

This page collects the environment variables that change how mise behaves. Set them in the environment that starts mise (your shell config files or a CI job). Writing them in `[env]` in `mise.toml` has no effect, because mise reads `[env]` only after it has finished reading these.

## Variables that correspond to settings

Each setting that you can write in `[settings]` has a corresponding environment variable. The name is `MISE_` followed by the setting name in upper case with `.` changed to `_`. An environment variable is stronger than a value in a config file.

| Environment variable | Setting | Description |
|---|---|---|
| `MISE_JOBS` | `jobs` | The number of jobs to run in parallel |
| `MISE_YES` | `yes` | Answers yes to every confirmation |
| `MISE_QUIET` | `quiet` | Suppresses all output except errors |
| `MISE_LOCKED` | `locked` | Requires lockfile URLs for installation |
| `MISE_OFFLINE` | `offline` | Stops all HTTP requests |
| `MISE_MINIMUM_RELEASE_AGE` | `minimum_release_age` | The period during which recently published versions are not chosen |
| `MISE_TASK_OUTPUT` | `task.output` | The output format of `mise run` |
| `MISE_TRUSTED_CONFIG_PATHS` | `trusted_config_paths` | Directories that are trusted without asking |
| `MISE_NO_ENV` | `no_env` | Does not read `[env]` in config files. Same as `--no-env` |
| `MISE_NO_HOOKS` | `no_hooks` | Does not run hooks. Same as `--no-hooks` |

## Variables that change how config files are loaded

| Environment variable | Description |
|---|---|
| `MISE_ENV` | The environments to load. `mise.<env>.toml` is read. You can write several, separated by commas. Same as `-E` |
| `MISE_<TOOL>_VERSION` | The version of that tool. Stronger than the requests in every config file. `mise shell` sets it |
| `MISE_NO_CONFIG` | If set to `1`, no config file is read. Same as `--no-config` |
| `MISE_GLOBAL_CONFIG_FILE` | The file to read as the global config |
| `MISE_IGNORED_CONFIG_PATHS` | Directories from which config files are not read |
| `MISE_SAFE` | If set to `1`, safe mode is on. A project's `[env]` and `[settings]` are ignored |

For the name `MISE_<TOOL>_VERSION`, write the tool name in upper case and change `-` to `_`. For `node`, it is `MISE_NODE_VERSION`.

## Variables that change directories

| Environment variable | Default location | Contents |
|---|---|---|
| `MISE_CONFIG_DIR` | `~/.config/mise` | Global config |
| `MISE_DATA_DIR` | `~/.local/share/mise` | Installed tools, plugins, shims |
| `MISE_CACHE_DIR` | `~/.cache/mise` | Cache |
| `MISE_STATE_DIR` | `~/.local/state/mise` | State such as trust records and the dotfiles history |
| `MISE_INSTALLS_DIR` | `~/.local/share/mise/installs` | The real executables of tools |

Use the same values in your shell, editor, and CI. If the values differ by place, one command cannot find the tools that another command installed.

## Variables for logs and output

| Environment variable | Description |
|---|---|
| `MISE_DEBUG` | If set to `1`, prints debug logs. Same as `-v` |
| `MISE_TRACE` | If set to `1`, prints even more detailed logs. Same as `-vv` |
| `MISE_LOG_LEVEL` | The log level. `trace`, `debug`, `info`, `warn`, `error` |
| `MISE_LOG_FILE` | Also writes the log to this file |
| `MISE_LOG_HTTP` | If set to `1`, shows every HTTP request that mise sent |
| `MISE_TIMINGS` | If set to `1`, shows how long each stage of a command took |
| `NO_COLOR` | If set, output has no color |

When something does not work, run with `MISE_DEBUG=1` to see which config files were read and what was asked of which backend.

## Variables for authentication

| Environment variable | Description |
|---|---|
| `MISE_GITHUB_TOKEN`, `GITHUB_TOKEN` | A token for the GitHub API. Relaxes the rate limit and makes it possible to install from private repositories |
| `MISE_GITLAB_TOKEN`, `GITLAB_TOKEN` | A token for the GitLab API |
| `MISE_SOPS_AGE_KEY`, `MISE_SOPS_AGE_KEY_FILE` | The key for decrypting files encrypted with SOPS |

If both `MISE_GITHUB_TOKEN` and `GITHUB_TOKEN` are set, `MISE_GITHUB_TOKEN` is used. You can check which token is used with `mise token github`.

## Variables read by the install script

These are read by the install script run with `curl https://mise.run | sh`. mise itself does not read them.

| Environment variable | Description |
|---|---|
| `MISE_VERSION` | The version to install (such as `v2026.11.14`) |
| `MISE_INSTALL_PATH` | The path at which to put the executable. The default is `~/.local/bin/mise` |
| `MISE_INSTALL_MUSL` | If set to `1`, installs the musl build |

## Variables that `mise` passes to tasks

When it runs a task, mise sets the following variables.

| Environment variable | Description |
|---|---|
| `MISE_TASK_NAME` | The name of the task being run |
| `MISE_CONFIG_ROOT` | The root of the config that defines the task |
| `MISE_ORIGINAL_CWD` | The directory where `mise run` was run |
| `usage_<name>` | The values of arguments and flags defined in `usage` |
