# Tasks

Every project has commands that you run again and again: tests, format checks, builds, deploys. Where they live varies from project to project (a `Makefile`, the `scripts` in `package.json`, shell scripts in `scripts/`), and prerequisites such as "the right version of Node.js is on `PATH`" are not written down anywhere.

A mise task does more than give a command a name: it runs the command together with its prerequisites. `mise run test` installs the tools in `[tools]` if they are missing, sets the variables in `[env]`, and then runs the task's command. It does not depend on whether you have activation on.

Tasks can be linked by dependencies. If a task named `ci` depends on `lint`, `test`, and `build`, `mise run ci` runs the three in parallel and runs `ci` itself after all of them succeed.

![The ci task depends on lint, test, and build, and the three run in parallel](../images/task-graph.svg)

## Two ways to write tasks

A task can be written in `mise.toml` or placed as an executable file.

| How to write it | Where it lives | Suited to |
|---|---|---|
| TOML task | `[tasks]` in `mise.toml` | Commands that take one or two lines, and tasks that only group other tasks |
| File task | Executable files under `mise-tasks/` | Long scripts, and scripts where you want editor completion or a linter |

Both run the same way with `mise run <name>` and appear the same way in `mise tasks ls`. The rule of thumb for choosing is the length of the script.

The examples in this chapter continue with the `~/src/hello` that you created in [Basic usage](../basics/README.md).
