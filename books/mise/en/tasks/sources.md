# `sources` / `outputs`: run only when something changed

You do not want a slow task such as a build or code generation to run when its inputs have not changed. mise tasks can do what `make` does when it compares file modification times to skip a rebuild.

## Declaring inputs and outputs

In the task, write the input files (`sources`) and the output files (`outputs`).

```toml
[tasks.bundle]
description = "Concatenate src into dist/bundle.js"
sources = ["src/**/*.js"]
outputs = ["dist/bundle.js"]
run = "mkdir -p dist && cat src/*.js > dist/bundle.js"
```

The first run executes the task, and the second run skips it.

```console
$ mise run bundle
[bundle] $ mkdir -p dist && cat src/*.js > dist/bundle.js
$ mise run bundle
[bundle] sources up-to-date, skipping
```

If you change a file in `sources`, the task runs again.

```console
$ touch src/greet.js
$ mise run bundle
[bundle] $ mkdir -p dist && cat src/*.js > dist/bundle.js
```

When a task succeeds, mise records the list of files that match `sources`, along with the size and modification time of each. On the next run, it compares against that record and runs the task if anything has changed. If a file in `outputs` is gone, the task runs even if `sources` has not changed.

The config file that defines the task also counts as an input. If you edit `mise.toml`, tasks that have `sources` run again, even if you only fixed a different task.

## `--force`: run without skipping

If you want to run the task even though the inputs have not changed, add `--force`.

```console
$ mise run --force bundle
[bundle] $ mkdir -p dist && cat src/*.js > dist/bundle.js
```

**Write `--force` before the task name.** If you write `mise run bundle --force`, `--force` is treated as an argument to the task, and mise skips the run. With `--force`, the task's dependencies also run without being skipped.

## Skipping also applies inside dependencies

A task that has `sources` is skipped in the same way when it is called as a dependency of another task.

```toml
[tasks.slow]
run = "sleep 1 && echo done"
depends = ["bundle"]
```

```console
$ mise run slow
[bundle] sources up-to-date, skipping
[slow] $ sleep 1 && echo done
done
Finished in 1.01s
```

For a task that groups many tasks, like `ci`, the parts that have not changed are skipped, so runs from the second time on are shorter.

## What to write in `sources`

In `sources`, write every file that affects the task's result. Besides the source code, build config files and the lockfiles that pin dependencies are inputs too. If you leave one out, the task can be skipped even though you changed it.

```toml
[tasks.bundle]
sources = ["src/**/*.js", "package.json", "package-lock.json"]
outputs = ["dist/bundle.js"]
```

You can also write `sources` without `outputs`. In that case, mise decides only by whether `sources` has changed since the previous run. This suits tasks that have no output files, such as linters.

## `mise watch`: run each time a file changes

After running the task, `mise watch` watches the files in `sources` and runs the task again each time one changes.

```console
$ mise watch bundle
```

It uses watchexec to watch files. If it is not installed, you can install it with `mise use -g watchexec`. What is watched is the `sources` of the task you specified and of its dependencies. If no task has `sources`, the whole current directory is watched.

One way to use it is to keep `mise watch test` running while you write tests. To stop it, press Ctrl-C.
