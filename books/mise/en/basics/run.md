# `mise run`: run a task

Which command runs the tests? What do you run before a build? Steps like these are often written in the README, but steps written as prose cannot be executed, so no one notices when they go stale. In mise, you write the steps as tasks in the `[tasks]` section of `mise.toml` and run them with `mise run`.

## Setting up an example

A task needs something to call, so you add one function and a test for it.

```console
$ cat package.json
{
  "name": "hello",
  "type": "module"
}
$ cat src/greet.js
export function greet(name) {
  return `Hello, ${name}!`;
}
$ cat test/greet.test.js
import assert from "node:assert/strict";
import { test } from "node:test";
import { greet } from "../src/greet.js";

test("greet", () => {
  assert.equal(greet("alice"), "Hello, alice!");
});
```

The test uses the test runner built into Node.js, so there are no packages to depend on.

## Writing tasks

Add two tasks to the end of `mise.toml`.

```toml
[tasks.test]
description = "Run the tests"
run = "node --test"

[tasks.hello]
description = "Print the Node.js version and NODE_ENV"
run = 'node -e "console.log(process.version, process.env.NODE_ENV)"'
```

`[tasks.<name>]` is a task definition, and you write the command to run in `run`. `description` is the description shown in the task list.

## Running tasks

```console
$ mise run hello
[hello] $ node -e "console.log(process.version, process.env.NODE_ENV)"
v24.22.3 development
```

The first line is the command that mise ran. The second line is its output: the Node.js version is the one specified in `[tools]`, and `NODE_ENV` has the value from `[env]`. A task runs in the same environment as `mise exec`. If a tool it needs is not installed, `mise run` installs it first.

You can run the tests the same way.

```console
$ mise run test
[test] $ node --test
✔ greet (0.627908ms)
ℹ tests 1
ℹ suites 0
ℹ pass 1
ℹ fail 0
ℹ cancelled 0
ℹ skipped 0
ℹ todo 0
ℹ duration_ms 61.43372
```

## Listing tasks

```console
$ mise tasks ls
hello  Print the Node.js version and NODE_ENV
test   Run the tests
```

When you open a project for the first time, look at this list first to see what it can do.

## Omitting `run`

If the task name does not collide with a mise subcommand, you can omit `run` and write `mise <task>`.

```console
$ mise hello
[hello] $ node -e "console.log(process.version, process.env.NODE_ENV)"
v24.22.3 development
```

In scripts and CI config, write out `mise run hello` in full. If mise gains a subcommand with the same name, the shortened form starts calling the subcommand instead.

## Checking the config so far

`mise config ls` lists the config files that are loaded in the current directory.

```console
$ mise config ls
~/src/hello/mise.toml  node, ripgrep
```

By now, `mise.toml` has the following content. The tools, environment variables, and tasks are all together in one file.

```toml
[tools]
node = "24"
ripgrep = "latest"

[env]
NODE_ENV = "development"

[tasks.test]
description = "Run the tests"
run = "node --test"

[tasks.hello]
description = "Print the Node.js version and NODE_ENV"
run = 'node -e "console.log(process.version, process.env.NODE_ENV)"'
```

Dependencies between tasks, arguments, and tasks split into separate files are covered in the [Tasks](../tasks/README.md) chapter in Part 2.
