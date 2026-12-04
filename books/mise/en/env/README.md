# Environment variables

There are too many places to set environment variables: shell config files, `.env`, CI settings screens, the top of a startup script. The same variable gets set in several places, and you lose track of which value the running program is actually seeing.

mise's `[env]` collects a project's environment variables in `mise.toml`, so that the same values are passed no matter which entry point you run from.

## Where the `[env]` variables are passed

| How you run | Is `[env]` passed? |
|---|---|
| `mise exec -- <command>` | Yes |
| `mise run <task>` | Yes. If the task has its own `env`, that is added too |
| A shell with activation | Yes. It is updated each time you change directories |
| shim | Passed to the program that the shim launches |

Check with the `NODE_ENV = "development"` that you created in [`mise set`: write an environment variable to the config](../basics/set.md).

```console
$ mise exec -- sh -c 'echo $NODE_ENV'
development
```

## Values in the config file override the original environment

**A value you write in `[env]` replaces a variable with the same name in the environment that started mise.**

```console
$ NODE_ENV=production mise exec -- sh -c 'echo $NODE_ENV'
development
```

Even if you write `NODE_ENV=production` in front of the command, the `development` in `[env]` is used. If you want "use the value if it is passed from outside, and otherwise use this one", use `default` for the value.

## Default values and removing a variable

```toml
[tools]
node = "24"

[env]
NODE_ENV = "development"
PORT = { default = "3000" }
NO_COLOR = false
```

`PORT` is a default value: if a non-empty value is already set, that one stays.

```console
$ mise exec -- sh -c 'echo "port=$PORT no_color=[$NO_COLOR]"'
port=3000 no_color=[]
$ PORT=8080 mise exec -- sh -c 'echo "port=$PORT"'
port=8080
```

If you set a value to `false`, that variable is removed. Even if `NO_COLOR` above is set in the shell or the global config, it is unset in this project.

## `mise env`: check the result

`mise env` prints all the variables that mise sets.

```console
$ mise env
unset NO_COLOR
export NODE_ENV=development
export PATH='/home/alice/.local/share/mise/installs/node/24/bin:/home/alice/.local/bin:/usr/local/bin:/usr/bin:/bin'
export PORT=3000
```

The output consists of shell statements, so `eval "$(mise env)"` applies it to the current shell once. To pass it to other programs, change the format with `--json` or `--dotenv`.

```console
$ mise env --dotenv
NODE_ENV=development
PORT=3000
```

The `--dotenv` output does not include `PATH`. You can use it to pass variables to tools that accept a file in `.env` format, such as Docker's `--env-file`.

## Which file's value is used

When the same variable is in several config files, the file closer to the current directory wins, and within the same directory, an override file such as `mise.local.toml` wins. The global config is the weakest. The full order is explained in [How config files layer](../config/README.md).

Within one file, `[env]` is evaluated from top to bottom. A later line can refer to a value set by an earlier line.

## Do not write variables that start with `MISE_` in `[env]`

Variables that change the behavior of mise itself, such as `MISE_DATA_DIR`, have no effect when written in `[env]`. mise has already finished reading them by the time it starts, and it reads `[env]` only after that. Set them in your shell config or as CI environment variables, or write them in `[settings]`.
