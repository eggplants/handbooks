# Reading `.tool-versions` and `.nvmrc`

A project that starts using mise usually has something there already: asdf's `.tool-versions` or nvm's `.nvmrc`. Not everyone on the team will move to mise on the same day, so for a while you want both tools to be able to read the same file.

## `.tool-versions`: the config file of `asdf`

mise reads asdf's `.tool-versions` as it is, with no configuration.

```console
$ cat .tool-versions
nodejs 22.23.5
jq 1.8.2
$ mise ls --current
jq    1.8.2    ~/src/legacy/.tool-versions  1.8.2
node  22.23.5  ~/src/legacy/.tool-versions  22.23.5
```

The name `nodejs` that asdf uses is treated as mise's `node`.

In a directory that has no `mise.toml` and only a `.tool-versions`, `mise use` writes to `.tool-versions` too.

```console
$ mise use shellcheck@0.11.0
mise by @jdx – installing 1 tool
mise ✓ shellcheck@0.11.0  395ms  shellcheck-v0.11.0.linux.x86_64.tar.xz
mise ████████████████ 1/1 · installed 1 tool in 396ms
mise ~/src/legacy/.tool-versions tools: shellcheck@0.11.0
$ cat .tool-versions
nodejs     22.23.5
jq         1.8.2
shellcheck 0.11.0
```

If you want it to write to `mise.toml`, create an empty `mise.toml` first (`touch mise.toml`). If both files are in the same directory and specify the same tool, `mise.toml` is used.

**In a `.tool-versions` that you share with asdf, write only exact versions.** mise accepts requests such as `22` and `latest` even in `.tool-versions`, but asdf can read only exact versions. Also, all you can write in `.tool-versions` is tool versions: you cannot write environment variables or tasks, and the file is not covered by a lockfile.

## `.nvmrc` and `.python-version`: version files of other tools

Files used by other version managers, such as `.nvmrc`, `.node-version`, `.python-version`, and `.ruby-version`, are called idiomatic version files in the mise documentation. These are not read unless you configure it.

```console
$ cat .nvmrc
24
$ mise ls --current
node  26.13.1  ~/.config/mise/config.toml  lts
```

`.nvmrc` is ignored, and the request in the global config is used. To have mise read it, enable it per tool.

```console
$ mise settings add idiomatic_version_file_enable_tools node
$ mise ls --current
node  24.22.3  ~/src/legacy/.nvmrc  24
```

This setting is written to the global config.

```toml
[settings]
idiomatic_version_file_enable_tools = ["node"]
```

You can also write it in the `[settings]` section of the project's `mise.toml`. Then `.nvmrc` is read in the environment of everyone who clones the project.

The files read by the main tools are as follows.

| Tool | Files read |
|---|---|
| `node` | `.nvmrc`, `.node-version`, `package.json` |
| `python` | `.python-version`, `.python-versions` |
| `ruby` | `.ruby-version`, `Gemfile` |
| `go` | `.go-version`, `go.mod`, `go.work` |
| `java` | `.java-version`, `.sdkmanrc` |
| `rust` | `rust-toolchain.toml` |
| `terraform` | `.terraform-version` |

**Once enabled, files that are not dedicated to versions, such as `package.json` and `go.mod`, are read as well.** If you run `mise config ls` in a directory where you enabled Node.js, `package.json` is listed as one of the config files. To exclude only specific files, add them to `idiomatic_version_file_disable_files` in the form `tool:filename`.

```console
$ mise settings add idiomatic_version_file_disable_files node:package.json
```

What mise reads are the entries that declare the version used to develop that project. `engines` in `package.json`, and two-number lines such as `go 1.24` in `go.mod`, express the minimum version supported, so they are not read.
