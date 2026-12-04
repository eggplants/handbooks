# `_.file` / `_.path` / `_.source`: read from files and scripts

Not every environment variable value can be written directly in `mise.toml`. The database to connect to differs from person to person, so you want it in `.env`. You want to add the project's `bin` directory to `PATH`. You want to compute a value with a command. For these needs, use the keys that start with `_` inside `[env]`. mise calls them directives.

```toml
[tools]
node = "24"

[env]
NODE_ENV = "development"
_.file = ".env"
_.path = ["bin", "node_modules/.bin"]
_.source = "scripts/env.sh"
```

They start with `_` to distinguish them from the names of environment variables. In every directive, relative paths are resolved from the project root (the directory that has `mise.toml`).

## `_.file`: read variables from a file

`_.file` loads the variables written in a file.

```console
$ cat .env
DATABASE_URL=postgres://localhost/hello
API_BASE=https://api.example.com
```

The extension determines the format. For `.json`, `.yaml`, and `.toml`, the top-level keys become variables. Any other name is read as dotenv format, a series of `NAME=value` lines.

It is not an error if the specified file does not exist. This lets you keep `.env` out of Git and have it read only in the environment of whoever put it there. The path can also be a glob such as `.env.*`. To read more than one file, use an array.

```toml
[env]
_.file = [".env", ".env.local"]
```

## `_.path`: add directories to `PATH`

`_.path` adds directories to the front of `PATH`. You can then call scripts in the project's `bin` and commands in `node_modules/.bin` by name alone.

```console
$ mise exec -- hi
hello from bin/hi
```

**To change `PATH`, use `_.path` instead of writing `PATH = "..."` in `[env]`.** A `PATH` key is ignored both by `mise exec` and in an activated shell. This is because mise tracks the `PATH` entries that it added, so that it can undo them when you leave the directory.

Directories from `_.path` are placed before the tools' directories. To place one after the tools, write `{ path = "bin", position = "append" }`.

## `_.source`: run a script to get variables

`_.source` runs a bash script the same way as `source` and takes in the variables that were `export`ed there.

```console
$ cat scripts/env.sh
export BUILD_ID="local-$(git rev-parse --short HEAD 2>/dev/null || echo nogit)"
```

The script runs each time mise computes the environment. In an activated shell, it can run at every prompt, so do not put slow operations in it, or operations that would cause trouble if run many times.

## Checking the result

With all three directives written, run `mise env`.

```console
$ mise env
export API_BASE='https://api.example.com'
export BUILD_ID=local-nogit
export DATABASE_URL='postgres://localhost/hello'
export NODE_ENV=development
export PATH='/home/alice/src/hello/bin:/home/alice/src/hello/node_modules/.bin:/home/alice/.local/share/mise/installs/node/24/bin:/home/alice/.local/bin:/usr/local/bin:/usr/bin:/bin'
```

The two variables from `.env`, the `BUILD_ID` computed by the script, and the first two directories of `PATH` are reflected.

`mise set` shows where each value came from.

```console
$ mise set
NODE_ENV      development                ~/src/hello/mise.toml
DATABASE_URL  postgres://localhost/hello ~/src/hello/.env
API_BASE      https://api.example.com    ~/src/hello/.env
BUILD_ID      local-nogit                ~/src/hello/scripts/env.sh
```

## Order of evaluation

Directives are evaluated in the order you wrote them. For example, you can use a variable set by a `_.source` script in a `_.path` that you wrote after it.

A single `[env]` table cannot contain the same key twice. When you want to use `_.source` in two places, or when you want to pass a variable that uses a script's result to another script, line up `[[env]]` entries instead of `[env]`.

```toml
[[env]]
_.source = "scripts/base.sh"

[[env]]
APP_URL = "https://{{ env.APP_HOST }}"
_.source = "scripts/urls.sh"
```

The `[[env]]` groups are evaluated from top to bottom. The second group uses `APP_HOST`, which `scripts/base.sh` `export`ed. You cannot mix `[env]` and `[[env]]` in one file.

## Directive options

Instead of a path, the three directives also accept a table with options.

| Option | Directives it works with | Meaning |
|---|---|---|
| `tools = true` | `_.file`, `_.path`, `_.source` | Evaluates after tools are loaded. It can use variables that tools set |
| `redact = true` | `_.file`, `_.source` | Treats all the loaded values as secrets |
| `find_up = true` | `_.file` | Searches for the file by walking up from the project root through parent directories |
| `position = "append"` | `_.path` | Adds after the tools' directories |

`redact` is explained on the next page, [Writing values: templates, required variables, secret values](values.md).
