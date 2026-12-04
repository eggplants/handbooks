# File tasks: turn a script into a task

Once the script you write in `run` grows past ten lines, it becomes hard to handle inside a TOML string. The editor does not highlight it as a shell script, and you cannot run ShellCheck on it. Move such tasks into files.

## Putting scripts in `mise-tasks/`

For an executable file in the project's `mise-tasks/` directory, the file name becomes the task name as it is.

```sh
#!/usr/bin/env bash
#MISE description="Print a greeting"
#USAGE arg "<name>" help="Who to greet"
#USAGE flag "-s --shout" help="Upper-case the greeting"
msg="Hello, ${usage_name}!"
if [ "${usage_shout:-false}" = "true" ]; then
  msg="${msg^^}"
fi
echo "$msg"
```

Save this as `mise-tasks/greet` and make it executable (`chmod +x mise-tasks/greet`). A file without the executable permission does not appear in the task list.

```console
$ mise run greet alice
[greet] $ ~/src/hello/mise-tasks/greet alice
Hello, alice!
```

## `#MISE`: write settings in comments

In a file task, you write the properties of a TOML task in comments that start with `#MISE`. What follows `#MISE` is written the same way as one line of TOML.

```sh
#MISE description="Build the CLI"
#MISE alias="b"
#MISE depends=["lint", "test"]
#MISE env={NODE_ENV = "production"}
```

Comments that start with `#USAGE` define arguments, which [`usage`: accept arguments and flags](arguments.md) explains.

## Choosing the language with the shebang

A file task is run by the program named in the shebang on the first line. It is not limited to bash. A task written in Node.js looks like the following. In a language with a different comment symbol, write it inside that language's comment, as in `//MISE`.

```js
#!/usr/bin/env node
//MISE description="Apply database migrations"
console.log(`migrating with node ${process.version}`);
```

The `node` that runs this task is the Node.js from `[tools]`. `mise run` sets up `PATH` before it starts the script, so the `env node` in the shebang finds the project's version.

## Grouping tasks in subdirectories

If you create a directory under `mise-tasks/`, the directory name and the file name joined with `:` become the task name. Put the Node.js script above at `mise-tasks/db/migrate`.

```console
$ ls -R mise-tasks
mise-tasks:
db
greet

mise-tasks/db:
migrate
$ mise tasks ls
build       Copy src into dist
ci          Lint, test and build
db:migrate  Apply database migrations
fmt         Format the code
greet       Print a greeting
lint        Check formatting
test        Run the tests
$ mise run db:migrate
[db:migrate] $ ~/src/hello/mise-tasks/db/migrate
migrating with node v24.22.3
```

TOML tasks and file tasks appear in a single list. If you give tasks a common prefix such as `db:` or `test:`, you can run them together with a wildcard, as in `mise run 'test:*'`.

## Directories where tasks can live

In addition to `mise-tasks/`, `.mise-tasks/`, `mise/tasks/`, `.mise/tasks/`, and `.config/mise/tasks/` are read as task directories by default. To use a different location, write it in `includes` of `[task_config]`. Once you do, the default directories are no longer read.

```toml
[task_config]
includes = ["scripts/tasks"]
```

**Do not define a task with the same name in both `mise.toml` and `mise-tasks/`.** You would have to remember which one is used, and it is a source of confusion when fixing one of them does not change the behavior.

## Global tasks

Tasks in `[tasks]` of the global config and file tasks placed in `~/.config/mise/tasks/` can be run from any directory. You can put scripts of your own that you use across projects here. If a project has a task with the same name, the project's task is used.
