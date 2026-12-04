# `mise settings`: change how `mise` itself behaves

So far, the config has been for projects: the tools to use, the environment variables to pass, the tasks to run. Separately, there are items that change how mise itself behaves: the number of jobs to run in parallel, whether to install missing tools automatically, and the period during which just-published versions are avoided. You write these in `[settings]`.

## Reading and writing settings

`mise settings set` writes to `[settings]` in the global config.

```console
$ mise settings set jobs 2
$ mise settings get jobs
2
$ cat ~/.config/mise/config.toml
[tools]
node = "lts"

[settings]
jobs = 2
```

Writing `mise settings jobs=2` does the same. To write to the project's config file, add `--local`.

`mise settings ls` shows the values written in config files, together with the files.

```console
$ mise settings ls
jobs  2 ~/.config/mise/config.toml
```

You can see all settings, including defaults, with `--all`. The version this book covers has more than 200 settings.

```console
$ mise settings ls --all | grep -E "^(jobs|minimum_release_age|auto_install|experimental) "
auto_install                                true
experimental                                false
jobs                                        8
minimum_release_age                         "7d"
```

To remove a value and return to the default, use `mise settings unset jobs`. To add a value to an array setting, use `mise settings add`.

## Which value is used

When the same setting appears in several places, the first one found in the following order is used.

1. Command-line options (`--jobs`, `--yes`, and so on)
2. The environment variable that corresponds to the setting (`MISE_JOBS`, and so on)
3. `[settings]` in the global config's override file (`config.override.toml`)
4. `[settings]` in the project's config files, starting with the one closest to the current directory
5. `[settings]` in the global config
6. `[settings]` in the system config (`/etc/mise/config.toml`)
7. The default value

The name of the environment variable is `MISE_` followed by the setting name in upper case with `.` changed to `_`. For `task.output`, it is `MISE_TASK_OUTPUT`.

```console
$ MISE_JOBS=8 mise settings get jobs
8
```

In CI, it is handy to set things with environment variables rather than placing a config file.

## Settings that work only in the global config

Some settings are ignored when written in a project's config file. These are the settings that decide what mise runs, trusts, and goes ahead with without confirmation. They are ignored so that a cloned repository cannot change them on its own, and they include `yes` (answers "yes" to every confirmation), `trusted_config_paths`, and `paranoid`. If you write one in a project, a warning says it was ignored.

## Commonly used settings

| Setting | Default | Description |
|---|---|---|
| `jobs` | `8` | The number of jobs to run in parallel. Used for installing tools and running tasks |
| `auto_install` | `true` | Installs missing tools automatically when a command needs them |
| `not_found_auto_install` | `true` | When the shell cannot find a command, installs the tool that provides it |
| `minimum_release_age` | 24 hours | The period during which recently published versions are not chosen |
| `lockfile` | Not set | If `true`, creates the lockfile automatically |
| `locked` | Not set | If `true`, requires lockfile URLs for installation. Same as `--locked` |
| `pin` | Not set | If `true`, `mise use` writes the exact version. Same as `--pin` |
| `idiomatic_version_file_enable_tools` | Empty | The tools for which version files such as `.nvmrc` are read |
| `trusted_config_paths` | Empty | Directories whose config files are trusted without asking |
| `experimental` | `false` | Enables experimental features |
| `offline` | Not set | Stops all HTTP requests and uses only installed tools and the cache |

The full list of settings and their environment variables is on the Settings page of the official documentation (<https://mise.jdx.dev/configuration/settings.html>).

## Experimental features

In the `mise --help` of the version this book covers, some subcommands are marked `[experimental]` (`mise daemons`, `mise deps`, `mise oci`, `mise secrets`, and others). They cannot be used unless you enable the `experimental` setting, and their behavior can change from release to release. This book does not cover them.
