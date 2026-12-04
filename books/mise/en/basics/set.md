# `mise set`: write an environment variable to the config

You cannot write environment variables that differ from project to project in your shell's config file. You want `NODE_ENV` or the URL you connect to to be set only while you are in that project. mise passes the variables you write in the `[env]` section of `mise.toml` to the commands you run in that project.

## Adding a variable

Pass `NAME=value` to `mise set`.

```console
$ mise set NODE_ENV=development
$ cat mise.toml
[tools]
node = "24"
ripgrep = "latest"

[env]
NODE_ENV = "development"
```

An `[env]` section was added. A command you run with `mise exec` gets this variable together with the tools.

```console
$ mise exec -- node -p process.env.NODE_ENV
development
```

## Checking the variables that are set

`mise set` with no arguments lists each variable, its value, and the file it is written in. If you pass only a name, it prints that variable's value.

```console
$ mise set GREETING=Hello
$ mise set
NODE_ENV  development ~/src/hello/mise.toml
GREETING  Hello       ~/src/hello/mise.toml
$ mise set GREETING
Hello
```

`mise env` prints the whole environment that mise prepares, in a form the shell can read. In addition to the variables in `[env]`, it includes the `PATH` for the tools.

```console
$ mise env
export GREETING=Hello
export NODE_ENV=development
export PATH='/home/alice/.local/share/mise/installs/node/24/bin:/home/alice/.local/share/mise/installs/ripgrep/latest/.mise-bins:/home/alice/.local/bin:/usr/local/bin:/usr/bin:/bin'
```

The directories for Node.js and ripgrep have been added to the front of `PATH`. `mise exec`, and the shell integration that appears later, apply the same content as this output to the environment.

## Removing a variable

`mise unset` removes a variable from `[env]`.

```console
$ mise unset GREETING
$ mise set
NODE_ENV  development ~/src/hello/mise.toml
```

**Do not write API keys or passwords directly in `mise.toml`, because it is a file you commit to the repository.** Put values that are yours alone in `mise.local.toml` or `.env`, and keep those files out of Git. How to write them is explained in [`_.file` / `_.path` / `_.source`: read from files and scripts](../env/directives.md) and [`mise.local.toml` and `MISE_ENV`: split config by person and environment](../config/environments.md).
