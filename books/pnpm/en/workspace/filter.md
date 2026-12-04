# `--filter` / `-r`: select the target projects

When you type `pnpm build` in a workspace, only the project in the current directory is built. To run the script in every project, add `-r` (`--recursive`). To select some of the projects, add `--filter` (`-F`).

## `-r`: run in every project

```console
$ pnpm -r build
packages/logger build$ echo building @acme/logger
packages/greet build$ echo building @acme/greet
packages/logger build: building @acme/logger
packages/logger build: Done
packages/greet build: building @acme/greet
packages/greet build: Done
apps/web build$ echo building @acme/web
apps/cli build$ echo building @acme/cli
apps/web build: building @acme/web
apps/web build: Done
apps/cli build: building @acme/cli
apps/cli build: Done
```

Each line starts with the project's directory. pnpm decides the order along the direction of dependencies, so the builds of `@acme/cli` and `@acme/web`, which use them, start only after the builds of `@acme/greet` and `@acme/logger` finish. Projects with no dependency between them run in parallel, so the order of lines within the same stage changes from run to run.

The root project is not included in `-r`. If the root also has the script and you want to run it too, add `--include-workspace-root`. Projects that have no script named `build` are skipped.

To ignore the dependency order and run everything at the same time, add `--parallel`. Use it for scripts that never finish, such as `dev` and `watch`.

## `--filter`: select projects

Pass a project name to `--filter`. Patterns that use `*` also work.

```console
$ pnpm --filter @acme/cli start alice
$ node index.js alice
[acme] hello, alice
```

Putting `...` before or after a name widens the selection by following dependencies.

![@acme/cli... selects cli and its dependencies, and ...@acme/greet selects greet and the projects that depend on it](../images/filter.svg)

`<name>...` selects the project and the projects it depends on. Use it when you want to build the libraries that `@acme/cli` needs before building it.

```console
$ pnpm --filter "@acme/cli..." build
packages/greet build$ echo building @acme/greet
packages/logger build$ echo building @acme/logger
packages/greet build: building @acme/greet
packages/greet build: Done
packages/logger build: building @acme/logger
packages/logger build: Done
apps/cli build$ echo building @acme/cli
apps/cli build: building @acme/cli
apps/cli build: Done
```

`...<name>` selects the project and the projects that depend on it. Use it when you have fixed a library and want to test the affected apps too.

```console
$ pnpm --filter "...@acme/greet" build
packages/greet build$ echo building @acme/greet
packages/greet build: building @acme/greet
packages/greet build: Done
apps/cli build$ echo building @acme/cli
apps/web build$ echo building @acme/web
apps/cli build: building @acme/cli
apps/cli build: Done
apps/web build: building @acme/web
apps/web build: Done
```

| Syntax | What is selected |
|---|---|
| `<name>` | That project. Patterns such as `@acme/*` also work |
| `<name>...` | That project and what it depends on |
| `<name>^...` | Only what it depends on (not the project itself) |
| `...<name>` | That project and what depends on it |
| `...^<name>` | Only what depends on it |
| `./<pattern>` | Projects that match a directory pattern (`"./packages/*"`) |
| `!<selector>` | Excludes from what was selected |
| `[<Git ref>]` | Projects with changes since that ref (`"[main]"`) |

You can write `--filter` as many times as you like, and the target is the union of everything selected. Put the selectors in quotes so that the shell does not interpret `...`, `!`, or `[`.

## Selecting only the projects that changed

`[<Git ref>]` selects the projects that contain files changed since that ref. Use it in a pull request's CI to build or test only the projects related to what changed. Try it on a branch where only `packages/logger` was changed.

```console
$ git diff --name-only main
packages/logger/index.js
$ pnpm --filter "[main]" build
$ echo building @acme/logger
building @acme/logger
$ pnpm --filter "...[main]" build
$ echo building @acme/logger
building @acme/logger
$ echo building @acme/cli
building @acme/cli
```

`...[main]` also selects the projects that depend on the changed projects. `@acme/cli`, which uses `@acme/logger`, was built as well.

## It works with `pnpm exec` too

`-r` and `--filter` work with many commands besides `pnpm run`, such as `pnpm exec`, `pnpm add`, `pnpm update`, and `pnpm list`.

```console
$ pnpm -r exec pwd
/home/alice/acme/packages/greet
/home/alice/acme/packages/logger
/home/alice/acme/apps/web
/home/alice/acme/apps/cli
```

If you run `pnpm add` at the workspace root, pnpm reports an error so that you confirm which project you meant to add to.

```console
$ pnpm add -D prettier
Error: ERR_PNPM_ADDING_TO_ROOT

  × Running this command will add the dependency to the workspace root, which might not be what you want - if you really meant it, make it explicit by running this command again with the -w flag (or --workspace-root). If you don't want to see this warning anymore, you may set the ignore-workspace-root-check setting to true.
```

To add to the root, use `-w` (`--workspace-root`), as in `pnpm add -w -D prettier`. With `-w`, the dependency is written to the root `package.json` no matter which directory you are in.
