# How config files layer

`node --version` returns a different version from the one you expected. You are sure you wrote `24` in `mise.toml`, but 26 is running. In such cases, the cause is usually in another config file, because mise reads several config files and layers them in any one directory.

## The files that are loaded

mise reads config in the following order, and what is read later overrides what was read earlier.

1. The system config (`/etc/mise/config.toml`)
2. The global config (`~/.config/mise/config.toml`)
3. The config files in each directory from the filesystem root down to the current directory

In other words, the closer a file is to the current directory, the stronger it is.

![On top of the global config, the parent directory, the project, and mise.local.toml are layered, and the value from the closest file is used](../images/config-hierarchy.svg)

`mise config ls` shows the loaded files in order, weakest first.

```console
$ cat ~/.config/mise/config.toml
[tools]
node = "lts"
$ cd ~/src/hello
$ mise config ls
~/.config/mise/config.toml  node
~/src/hello/mise.toml       node, ripgrep
$ mise ls --current
node     24.22.3  ~/src/hello/mise.toml  24
ripgrep  16.0.0   ~/src/hello/mise.toml  latest
```

Both the global config and the project's `mise.toml` specify `node`, and the project's is used. The third column of `mise ls --current` is the file that won. In the home directory, only the global config is read.

```console
$ cd ~ && mise config ls && mise ls --current
~/.config/mise/config.toml  node
node  26.13.1  ~/.config/mise/config.toml  lts
```

## Values layer item by item

Overriding happens item by item, not file by file.

| Section | How it layers |
|---|---|
| `[tools]` | Per tool. A request in a closer file replaces that tool's request, options and all. Other tools are inherited |
| `[env]` | Per variable |
| `[tasks]` | Per task name. A task in a closer directory replaces the parent's task |
| `[settings]` | Per setting |

If the global config has `node` and `python` and the project has only `node`, that project uses the project's `node` and the global `python`.

Config in parent directories is also read, so an environment variable written in `~/work/mise.toml` is passed to every project under `~/work`. You can use this to separate the Git user or the cloud profile for work and personal projects.

## Files within one directory

Even within a single directory, files with several names are read. The main ones are listed below, strongest first.

| File | Purpose |
|---|---|
| `mise.local.toml` | Overrides that are yours alone. Keep it out of Git |
| `mise.toml` | Config shared by the team |
| `mise/config.toml`, `.mise/config.toml`, `.config/mise.toml`, `.config/mise/config.toml` | When you want to put config in a subdirectory |
| `.tool-versions` | Tool versions shared with asdf |

`mise.toml` and `mise.local.toml` are also read under names with a leading `.` (`.mise.toml`, `.mise.local.toml`).

## Where `mise use` and `mise set` write

The commands that write config write to the shared file in the closest directory that has config.

```console
$ mkdir -p docs && cd docs && mise use jq@1.8
mise by @jdx – installing 1 tool
mise ⇢ jq@1.8.2  0ms · already installed
mise ████████████████ 1/1 · installed 0 tools · 1 already installed in 1ms
mise ~/src/hello/mise.toml tools: jq@1.8.2
```

`docs/` has no config file, so mise wrote to the parent's `~/src/hello/mise.toml` instead of creating a new one. To choose where it writes yourself, use the following options.

| Option | Where it writes |
|---|---|
| No option | `mise.toml` in the closest directory that has config. If there is config nowhere, it creates `mise.toml` in the current directory. In the home directory, it writes to the global config |
| `-g`, `--global` | The global config |
| `--env local` | `mise.local.toml` |
| `--env <name>` | `mise.<name>.toml` |
| `--path <file>` | The file you specify |

## Making the global config stronger than the project

Normally, the project's config beats the global config. When you want your own values to win in every project (for example, when you always want the cloud profile to be yours), put `config.override.toml` next to the global config. The values in this file are stronger than the project's `mise.toml` and `mise.local.toml`.

```toml
# write this in ~/.config/mise/config.override.toml
[env]
AWS_PROFILE = "personal"
```

If you add `--override`, as in `mise set --override AWS_PROFILE=personal`, you can write to this file with a command.

## Splitting config

When the global config grows long, you can split it by putting `*.toml` files in `~/.config/mise/conf.d/`. The files are read in name order, and `config.toml` is read after them. If the same item appears in both, the one in `config.toml` is used. Projects also read `mise/conf.d/`, `.mise/conf.d/`, and `.config/mise/conf.d/` in the same way.

## Declaring the required `mise` version

You want to avoid a confusing error when an older mise reads a `mise.toml` that uses newer features. If you write `min_version`, a mise older than that prints how to update and stops with an error.

```toml
min_version = "2026.10.0"
```

If you want only a warning without stopping, write `min_version = { soft = "2026.10.0" }`.
