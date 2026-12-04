# `[tasks]`: write tasks in `mise.toml`

In [`mise run`: run a task](../basics/run.md), you wrote two tasks, `test` and `hello`. Here, you add a format check and a build, and create a task that runs them together.

```toml
[tools]
node = "24"
"npm:prettier" = "3"

[env]
NODE_ENV = "development"

[tasks.test]
description = "Run the tests"
run = "node --test"

[tasks.lint]
description = "Check formatting"
alias = "l"
run = "prettier --check src test"

[tasks.build]
description = "Copy src into dist"
run = [
  "mkdir -p dist",
  "cp src/*.js dist/",
]

[tasks.ci]
description = "Lint, test and build"
depends = ["lint", "test", "build"]
```

## `run`: the commands to run

In `run`, write one command, or several as an array. The commands in an array run from top to bottom, and if one fails, the rest do not run.

```console
$ mise run build
[build] $ mkdir -p dist
[build] $ cp src/*.js dist/
```

A task runs in the directory that contains `mise.toml`, no matter which directory you call it from. Even from inside `src/`, `mise run build` works the same way. If you want a task to run in the directory you called it from, write `dir = "{{cwd}}"` in the task.

A task whose only property is `run` can be written on one line.

```toml
[tasks]
test = "node --test"
```

## `description` / `alias`: description and alias

`description` is shown in `mise tasks ls`.

```console
$ mise tasks ls
build  Copy src into dist
ci     Lint, test and build
lint   Check formatting
test   Run the tests
```

If you write an `alias`, you can also run the task by a shorter name.

```console
$ mise run l
[lint] $ prettier --check src test
Checking formatting...
All matched files use Prettier code style!
```

`prettier` is something you added to `[tools]` for this task. If you write the tools a task uses in `[tools]`, `mise run` sets them up. A tool that only one task uses can also be written in the task's `tools` property (`tools = { "npm:prettier" = "3" }`).

## `depends`: tasks to run first

`ci` has no `run`, only `depends`. The tasks listed in `depends` run before that task.

```console
$ mise run ci
[test] $ node --test
[build] $ mkdir -p dist
[lint] $ prettier --check src test
[build] $ cp src/*.js dist/
[build] Finished in 10.0ms
[lint] Checking formatting...
[test] ✔ greet (0.641319ms)
[test] ℹ tests 1
[test] ℹ suites 0
[test] ℹ pass 1
[test] ℹ fail 0
[test] ℹ cancelled 0
[test] ℹ skipped 0
[test] ℹ todo 0
[test] ℹ duration_ms 62.935483
[test] Finished in 97.4ms
[lint] All matched files use Prettier code style!
[lint] Finished in 122.8ms
Finished in 125.5ms
```

The three tasks run in parallel. Their output is interleaved, so each line starts with the name of its task. Because they run in parallel, the order of the lines changes from run to run.

**The order of the `depends` array does not set the order of execution.** Tasks that do not depend on each other run at the same time. If you want `build` to run after `test`, write `depends = ["test"]` in `build`. You can reduce the number of tasks that run at once with `-j`, as in `mise run -j 1 ci`.

You can check the shape of the dependencies with `mise tasks deps`.

```console
$ mise tasks deps ci
ci
├── build
├── test
└── lint
```

If any dependency fails, the tasks that depend on it do not run.

## Running several tasks at once

Even without writing dependencies, you can run several tasks in parallel by separating them with `:::` on the command line.

```console
$ mise run lint ::: test
```

## Passing arguments to a task

Arguments you write after the task name are appended to the end of the task's command. If they could be confused with mise's own options, separate them with `--`.

```console
$ mise run test -- --test-reporter=dot
[test] $ node --test '--test-reporter=dot'
.
```

When `run` is an array, they are appended to the last command. How to name and validate arguments is explained in [`usage`: accept arguments and flags](arguments.md).

## `env`: environment variables for one task

Variables you write in a task's `env` are passed to that task only. They are added on top of the variables in `[env]`.

```toml
[tasks.test]
description = "Run the tests"
env = { NODE_ENV = "test" }
run = "node --test"
```

A task's `env` is not passed to the tasks that it depends on.

## Adding a task with a command

`mise tasks add` appends a task to `mise.toml`. What follows `--` is the command.

```console
$ mise tasks add fmt --description "Format the code" -- prettier --write src test
mise task fmt added to ~/src/hello/mise.toml
$ tail -4 mise.toml

[tasks.fmt]
description = "Format the code"
run = "prettier --write src test"
```

## Inspecting tasks

`mise tasks info` shows the definition of one task. It also tells you which file defines it.

```console
$ mise tasks info build
Task: build
Description: Copy src into dist
Source: ~/src/hello/mise.toml

Run:
  mkdir -p dist
  cp src/*.js dist/

Usage Spec:
  name build
  bin build
```

If you try to run a task that does not exist, the list of available tasks is shown.

```console
$ mise run nosuch
mise ERROR no task nosuch found

Available tasks:
  Name   Description
  build  Copy src into dist
  ci     Lint, test and build
  lint   Check formatting
  test   Run the tests
mise ERROR Version: 2026.11.14 linux-x64 (2026-11-24)
mise ERROR Run with --verbose or MISE_VERBOSE=1 for more information
```

`mise run` with no arguments runs the task named `default`. If there is no `default`, the same list is shown.
