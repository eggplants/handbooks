# Config files and locations

This page gathers the files and directories that mise reads and writes in one place. Each is explained on the page it links to.

## Project config files

Within a single directory, the higher a file is in the table, the stronger it is.

| File | Purpose |
|---|---|
| `mise.<env>.local.toml` | Overrides that are yours alone, in one environment |
| `mise.local.toml` | Overrides that are yours alone. Keep it out of Git |
| `mise.<env>.toml` | Config that is read when you select an environment with `MISE_ENV` or `-E` |
| `mise.toml` | Config shared by the team |
| `mise/config.toml`, `.mise/config.toml`, `.config/mise.toml`, `.config/mise/config.toml` | When you put config in a subdirectory |
| `mise/conf.d/*.toml`, `.mise/conf.d/*.toml`, `.config/mise/conf.d/*.toml` | Split config. Read in name order |
| `.tool-versions` | Tool versions shared with asdf |
| `.nvmrc`, `.python-version`, and others | Version files of other tools. Read only when you enable them per tool |

For how they layer, see [How config files layer](../config/README.md) and [`mise.local.toml` and `MISE_ENV`: split config by person and environment](../config/environments.md). For version files, see [Reading `.tool-versions` and `.nvmrc`](../tools/version-files.md).

## Other files placed in a project

| File | Purpose |
|---|---|
| `mise.lock` | The resolved versions, URLs, and checksums of the tools in `mise.toml`. Commit it |
| `mise.<env>.lock`, `mise.local.lock` | Lockfiles for the tools in `mise.<env>.toml` and `mise.local.toml` |
| `.mise/locks/` | Records of the dependencies of tools from `npm:` and `pypi:`. Commit it |
| `mise-tasks/` | File tasks. `.mise-tasks/`, `mise/tasks/`, `.mise/tasks/`, and `.config/mise/tasks/` are read too |
| `.miserc.toml` | Config that is read before all other config. Write things such as the default environment selection |

Lockfiles are explained in [`mise.lock`: lock the resolved versions](../tools/lock.md), and file tasks in [File tasks: turn a script into a task](../tasks/file.md).

## Global config

These live in `~/.config/mise`. They are weaker than project config.

| File | Purpose |
|---|---|
| `config.toml` | The global config. Written by `mise use -g` and `mise settings set` |
| `config.local.toml` | Config for that machine only. Not shared in the dotfiles history. `mise dot origin set` writes the origin's location here |
| `config.<env>.toml` | Global config that is read when you select an environment |
| `config.override.toml` | Overrides that are stronger than project config |
| `conf.d/*.toml` | Split global config |
| `tasks/` | File tasks that you can run from any directory |
| `mise.lock` | The lockfile for the tools in the global config. Created by `mise lock --global` |
| `miserc.toml`, `miserc.local.toml` | Config that is read before all other config |

The system-wide config is `/etc/mise/config.toml`, and it is weaker than the global config.

## Where data is stored

These are the default locations on Linux and macOS.

| Directory | Contents | Environment variable that changes it |
|---|---|---|
| `~/.config/mise` | Global config | `MISE_CONFIG_DIR` |
| `~/.local/share/mise` | Installed tools, plugins, shims | `MISE_DATA_DIR` |
| `~/.local/share/mise/installs/<tool>/<version>` | The real executables of tools | `MISE_INSTALLS_DIR` |
| `~/.local/share/mise/shims` | Shims | The `shims_dir` setting |
| `~/.local/share/mise/bootstrap-repo` | The repository fetched by `mise bootstrap --from` | |
| `~/.local/state/mise` | Trust records, records of loaded config files, records of task runs, the dotfiles history | `MISE_STATE_DIR` |
| `~/.local/state/mise/history/repo.git` | The Git repository of the dotfiles history | |
| `~/.cache/mise` (`~/Library/Caches/mise` on macOS) | Data that can be recreated, such as the lists of tool versions | `MISE_CACHE_DIR` |

If you have set `XDG_CONFIG_HOME`, `XDG_DATA_HOME`, `XDG_STATE_HOME`, or `XDG_CACHE_HOME`, the `mise` directory under each is used. On Windows, the global config lives in `%USERPROFILE%\.config\mise` and tools in `%LOCALAPPDATA%\mise`.

`mise doctor` shows the directories actually in use.

```console
$ mise doctor | sed -n "/^dirs:/,/^$/p"
dirs:
  cache: ~/.cache/mise
  config: ~/.config/mise
  data: ~/.local/share/mise
  shims: ~/.local/share/mise/shims
  system_shims: /usr/local/share/mise/shims
  state: ~/.local/state/mise

```

You can delete the cache with `mise cache clear`. Installed tools remain. If you delete the state directory (`~/.local/state/mise`), you lose the trust records and the dotfiles history.

## Sections of `mise.toml`

The sections this book covers are summarized below.

| Section | Contents | Page that explains it |
|---|---|---|
| `[tools]` | Tools and version requests | [How tool versions are decided](../tools/README.md) |
| `[env]` | Environment variables | [Environment variables](../env/README.md) |
| `[tasks]` | Tasks | [Tasks](../tasks/README.md) |
| `[task_config]` | How tasks are loaded | [File tasks: turn a script into a task](../tasks/file.md) |
| `[settings]` | mise's own settings | [`mise settings`: change how `mise` itself behaves](../config/settings.md) |
| `min_version` | The required mise version | [How config files layer](../config/README.md) |
| `[dotfiles]` | Tracking, deploying, and partial edits | [dotfiles](../dotfiles/README.md) |
| `[bootstrap]` | Machine setup | [bootstrap](../bootstrap/README.md) |

There are others, such as `[vars]`, which holds values used only in templates; `[hooks]`, which runs commands on events such as entering or leaving a directory; and `[tool_alias]`, which gives aliases to tool names. The whole list is in the official documentation at <https://mise.jdx.dev/configuration.html>.
