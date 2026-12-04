# `mise.local.toml` and `MISE_ENV`: split config by person and environment

When a team shares `mise.toml`, two kinds of "I want to change this just for me" come up. One is a difference between people, such as your own database connection or a new version you want to try. The other is a difference between environments, such as values that change between development and production. Use `mise.local.toml` for the former and `MISE_ENV` for the latter.

## `mise.local.toml`: overrides that are yours alone

`mise.local.toml` is stronger than the `mise.toml` in the same directory. If you add `--env local` to `mise use`, it writes to this file.

```console
$ mise use --env local node@26
mise by @jdx – installing 1 tool
mise ⇢ node@26.13.1  2ms · already installed
mise ████████████████ 1/1 · installed 0 tools · 1 already installed in 2ms
mise ~/src/hello/mise.local.toml tools: node@26.13.1
$ cat mise.local.toml
[tools]
node = "26"
```

`mise.toml` stays at `24`, and 26 is used only in your environment.

```console
$ mise config ls
~/.config/mise/config.toml   node
~/src/hello/mise.toml        node, ripgrep
~/src/hello/mise.local.toml  node
$ mise ls --current
node     26.13.1  ~/src/hello/mise.local.toml  26
ripgrep  16.0.0   ~/src/hello/mise.toml        latest
```

You can write environment variables the same way.

```console
$ mise set --env local DATABASE_URL=postgres://localhost/hello
$ cat mise.local.toml
[tools]
node = "26"

[env]
DATABASE_URL = "postgres://localhost/hello"
```

**`mise.local.toml` is only a fixed file name; it is not automatically excluded from Git.** Add `mise.local.toml` and `mise.*.local.toml` to `.gitignore`. It is not encrypted either, so secret values you write here sit on disk in plain text.

## `MISE_ENV`: config for each environment

A file named `mise.<name>.toml` is read only when you select the environment of that name. Write the production values in `mise.production.toml`.

```console
$ cat mise.production.toml
[env]
NODE_ENV = "production"
```

You select an environment with the `-E` option or the environment variable `MISE_ENV`.

```console
$ mise exec -- sh -c 'echo $NODE_ENV'
development
$ mise -E production exec -- sh -c 'echo $NODE_ENV'
production
$ MISE_ENV=production mise run hello
[hello] $ node -e "console.log(process.version, process.env.NODE_ENV)"
v24.22.3 production
```

Even when you select an environment, `mise.toml` is still read. The environment's file is layered on top of it.

```console
$ mise -E production config ls
~/.config/mise/config.toml        node
~/src/hello/mise.toml             node, ripgrep
~/src/hello/mise.production.toml  (none)
```

You can select several environments separated by commas (`MISE_ENV=ci,test`). If both set the same value, the one from the environment written later is used.

**Selecting a `MISE_ENV` does not automatically change application variables such as `NODE_ENV`.** All that mise changes is which config files it loads. Write the values you want to pass to the application in the environment file's `[env]`, as in the example above.

To write to an environment's file, use `--env` on the subcommand.

```console
$ mise set --env staging API_BASE=https://staging.example.com
$ cat mise.staging.toml
[env]
API_BASE = "https://staging.example.com"
```

`-E`, written right after `mise`, only selects which files to load. It does not change where mise writes.

## The order of file strength

Within one directory, the files are stronger in the following order.

| File | Purpose |
|---|---|
| `mise.<env>.local.toml` | Overrides that are yours alone, in one environment |
| `mise.local.toml` | Overrides that are yours alone |
| `mise.<env>.toml` | Shared config for one environment |
| `mise.toml` | Shared config |

`mise.local.toml` is stronger than a committed `mise.production.toml`. Even when you have selected the production environment, the values in your own `mise.local.toml` are used. If you want to use your own value only in one environment, write it in `mise.production.local.toml`.

## Setting the default environment

You cannot select an environment inside `mise.toml`, because the environment selection decides which config files are read. If you do not want to add `-E` every time, write it in `.miserc.toml`. mise reads this file before any other config.

```toml
# write this in .miserc.toml
env = ["development"]
```

Write a choice that is yours alone in `.miserc.local.toml`, and a choice for the whole machine in `~/.config/mise/miserc.local.toml`.
