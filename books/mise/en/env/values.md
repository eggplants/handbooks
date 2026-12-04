# Writing values: templates, required variables, secret values

If you write `LOG_DIR = "/home/alice/src/hello/log"` in `mise.toml` and commit it, it will not work in anyone's environment but alice's. A value mixes parts that change from machine to machine with parts that the project fixes. Templates let you write the changing parts as expressions.

```toml
[tools]
node = "24"

[env]
APP_ROOT = "{{config_root}}"
LOG_DIR = "{{env.APP_ROOT}}/log"
CACHE_DIR = "${XDG_CACHE_HOME:-$HOME/.cache}/hello"
NODE_MAJOR = { value = "{{ tools.node.version | split(pat='.') | first }}", tools = true }
DATABASE_URL = { required = "Set DATABASE_URL in mise.local.toml" }
API_TOKEN = { value = "s3cret-token", redact = true }

[tasks.show]
run = 'echo "token=$API_TOKEN node=$NODE_MAJOR"'
```

The rest of this page goes through this config from the top line down.

## Templates

The values in `[env]` are processed by a template engine called Tera. The parts enclosed in double curly braces are expressions.

In the config above, `config_root`, used for `APP_ROOT`, is a variable that stands for the project root. `env.APP_ROOT` in `LOG_DIR` reads the environment variable `APP_ROOT`. `[env]` is evaluated from top to bottom, so it can use a value set on the line just before.

Commonly used variables and functions include the following.

```text
{{ config_root }}          The project root that contains the config file
{{ cwd }}                  The directory where mise was run
{{ env.HOME }}             An environment variable
{{ os() }}                 The name of the OS (linux, macos, windows)
{{ arch() }}               The CPU type
{{ exec(command="...") }}  The result of running a command
```

## Shell-style expansion

The `CACHE_DIR` line is written in the same `$VAR` form that the shell uses.

| Notation | Result |
|---|---|
| `$VAR`, `${VAR}` | The value of `VAR` |
| `${VAR:-default}` | `default` if `VAR` is unset or empty |
| `${VAR-default}` | `default` if `VAR` is unset. If it is empty, it stays empty |
| `$$` | The character `$` |

This expansion happens after the template is processed. If you refer to an undefined variable without a default, the string stays as you wrote it and a warning is printed.

## `tools = true`: use information about tools

mise evaluates `[env]` before it loads tools. This is so that variables that affect tool installation (such as `CFLAGS` for builds) can be set in `[env]`. As a result, an ordinary value cannot refer to information about tools.

A variable with `tools = true` is evaluated after the tools are loaded. The `NODE_MAJOR` line splits `tools.node.version` (`24.22.3`) at `.` and takes the first part.

## `required`: stop if the variable is not set

This file does not decide a value for `DATABASE_URL`. `required` declares that someone else must set this variable. If it is not set, mise stops with an error.

```console
$ mise env
mise ERROR Required environment variable 'DATABASE_URL' is not defined. It must be set before mise runs or in a later config file. (Required in: ~/src/hello/mise.toml)
Help: Set DATABASE_URL in mise.local.toml
mise ERROR Version: 2026.11.14 linux-x64 (2026-11-24)
mise ERROR Run with --verbose or MISE_VERBOSE=1 for more information
```

The string passed to `required` is shown as `Help:`. You can write `true` instead of a string.

You can set the value in any of these places: the environment that starts mise, `mise.local.toml`, the config of a parent directory or the global config, or a `.env` read with `_.file`. Here, you write it in `mise.local.toml`.

```console
$ cat mise.local.toml
[env]
DATABASE_URL = "postgres://localhost/hello"
$ mise env
export API_TOKEN=s3cret-token
export APP_ROOT=/home/alice/src/hello
export CACHE_DIR=/home/alice/.cache/hello
export DATABASE_URL='postgres://localhost/hello'
export LOG_DIR=/home/alice/src/hello/log
export NODE_MAJOR=24
export PATH='/home/alice/.local/share/mise/installs/node/24/bin:/home/alice/.local/bin:/usr/local/bin:/usr/bin:/bin'
```

The template, the shell-style expansion, and the tool information each ended up as a value.

`mise exec`, `mise run`, and `mise env` stop with an error, but an activated shell only prints a warning and keeps working. This avoids making the prompt unusable just because a variable is missing.

## `redact`: hide from output

A variable with `redact = true` is treated as a secret and is masked in the output of tasks.

```console
$ mise run show
[show] $ echo "token=$API_TOKEN node=$NODE_MAJOR"
token=[redacted] node=24
```

The task receives the real value, and mise replaces it when it displays the output. This prevents the value from remaining in CI logs.

**`redact` only hides the display; it does not encrypt the value.** The value is written in plain text in `mise.toml`, and `mise env` and `mise set API_TOKEN` print the real value. The `API_TOKEN` in the example above is written that way for explanation only; you must not write a real secret in `mise.toml` and commit it.

## Where to keep secret values

It helps to think of ways to keep secret values out of the repository in stages.

1. Keep them in a file that you have excluded from Git. Write them in `mise.local.toml`, or in a `.env` that you read with `_.file`, and add that file to `.gitignore`. If you write only a declaration with `required` in `mise.toml`, you notice from the error when someone forgets to provide the value. With `_.file = { path = ".env", redact = true }`, all the loaded values are masked.
2. Encrypt them and commit them. mise can decrypt JSON, YAML, and TOML files encrypted with SOPS when it loads them with `_.file`. You pass the decryption key in an environment variable such as `MISE_SOPS_AGE_KEY`.
3. Fetch them from a secrets management service. The official documentation describes how to combine mise with fnox, a tool by the same author.

This book uses only the first. For the second and third, see the Secrets page of the official documentation (<https://mise.jdx.dev/environments/secrets/>).
