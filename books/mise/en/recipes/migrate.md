# Migrating from `asdf` or `nvm`

Switching version managers is a daunting prospect. Every project has its own config files, and not everyone on the team can move on the same day. mise can read existing files as they are, so you can move gradually, starting from one project.

## Checking before you move

Before you change your shell config, see how mise behaves in an existing project. In a project that has a `.tool-versions`, run the following.

```console
$ mise config ls
~/.config/mise/config.toml   node
~/src/legacy/.tool-versions  node, jq
$ mise ls --current
jq    1.8.2    ~/src/legacy/.tool-versions  1.8.2
node  22.23.5  ~/src/legacy/.tool-versions  22.23.5
```

The `.tool-versions` is read and the versions are recognized. Install the missing tools with `mise install` and confirm that they work with `mise exec -- node --version`.

**mise does not reuse tools that asdf or nvm installed.** It installs the same versions again into its own location (`~/.local/share/mise/installs`). This uses extra disk space, but it also means the two tools never rewrite the same directory and break it.

## Switching the shell config

Once you have confirmed that the project works with mise, remove the old tool's lines from your shell config and add mise's.

- asdf: remove the line that loads `asdf.sh` and the line that adds asdf's shim directory to `PATH`.
- nvm: remove the line that loads `nvm.sh`.
- pyenv, rbenv: remove lines such as `eval "$(pyenv init -)"`.

Then add `eval "$(mise activate bash)"` ([`mise activate`: integrate with your shell](../basics/activate.md)). Open a new shell and confirm with `mise doctor` and `command -v node` that mise's tools are in use.

If you integrate both the old tool and mise at once, which `node` runs depends on the order of `PATH`. When you switch, keep only one.

## Converting `.tool-versions` to `mise.toml`

mise works with `.tool-versions` as it is, but you cannot write environment variables or tasks in it, and it is not covered by a lockfile. You can convert it to `mise.toml` with `mise generate config`. `--dry-run` shows the result first.

```console
$ mise generate config --tool-versions .tool-versions --dry-run
mise would write to mise.toml
[tools]
jq = "1.8.2"
node = "22.23.5"

$ mise generate config --tool-versions .tool-versions
mise writing to mise.toml
```

The name `nodejs` that asdf uses was changed to `node`. If nobody on the team uses asdf any more, delete `.tool-versions`.

```console
$ rm .tool-versions && mise ls --current
jq    1.8.2    ~/src/legacy/mise.toml  1.8.2
node  22.23.5  ~/src/legacy/mise.toml  22.23.5
```

While people who use asdf remain, keep `.tool-versions` and write only exact versions in it. To update it from mise, specify the file and add `--pin`, as in `mise use --path .tool-versions --pin node@24`.

## Continuing to use `.nvmrc` and `.python-version`

The version files of nvm and pyenv are read if you enable them per tool.

```console
$ mise settings add idiomatic_version_file_enable_tools node
```

You can move to mise while keeping the files, so it is no problem if someone keeps using nvm. For details, see [Reading `.tool-versions` and `.nvmrc`](../tools/version-files.md).

## Moving your global versions

asdf's global versions are written in `~/.tool-versions`. mise also reads `.tool-versions` in parent directories, so in projects under your home directory, this file keeps taking effect.

To move to mise's global config, set the versions you want one by one with `mise use -g`.

```console
$ mise use -g node@24 python@3.14
```

After confirming that it works, delete `~/.tool-versions`.

## Command equivalents

| What you do | asdf | mise |
|---|---|---|
| Install a version | `asdf install nodejs 24.0.0` | `mise install node@24.0.0` |
| Set the project's version | `asdf set nodejs 24.0.0` | `mise use node@24.0.0` (also installs) |
| Set your default version | `asdf set -u nodejs 24.0.0` | `mise use -g node@24.0.0` |
| Add a plugin | `asdf plugin add nodejs` | Not needed for tools in the registry |
| List what is installed | `asdf list nodejs` | `mise ls node` |
| List what can be installed | `asdf list all nodejs` | `mise ls-remote node` |
| See the versions currently active | `asdf current` | `mise ls --current` |
| Find the real executable of a command | `asdf which node` | `mise which node` |
| Uninstall | `asdf uninstall nodejs 24.0.0` | `mise uninstall node@24.0.0` |

The equivalents of nvm's `nvm install 24` and `nvm use 24` are `mise install node@24` and `mise shell node@24`. For a project's version, either have mise read `.nvmrc` or write it in `mise.toml` with `mise use node@24`.

**`mise set` is not the same as asdf's `asdf set`.** `mise set` sets environment variables. What decides a tool's version is `mise use`.

## Where the behavior differs

- With asdf, a shim decides the version each time you call a command. With mise, an activated shell rewrites `PATH` at the prompt and runs the command's real executable directly. mise has shims too, but they are for programs that do not read your shell config.
- With asdf, you need to add a plugin for each tool. Plugins are shell scripts that run on your machine at every installation. mise installs the tools in its registry from built-in backends, without plugins. asdf plugins can also be used as the `asdf:` backend.
- nvm installs only Node.js. Once you move to mise, you can manage Python and command-line tools such as `jq` in the same `mise.toml`.
