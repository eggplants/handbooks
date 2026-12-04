# `pnpm exec`: run a dependency's command

Even after you add `prettier` to `devDependencies`, typing `prettier` in the shell gives "command not found". The command lives in the project's `node_modules/.bin`, which is not on your PATH. `pnpm exec` adds `node_modules/.bin` to the front of PATH and then runs the command.

```console
$ pnpm exec prettier --check src
Checking formatting...
All matched files use Prettier code style!
```

It corresponds to npm's `npx prettier`, but `pnpm exec` looks for commands only in `node_modules/.bin` and on PATH. If it does not find one, it does not fetch it from the registry.

```console
$ pnpm exec nosuchcmd
Error: ERR_PNPM_RECURSIVE_EXEC_FIRST_FAIL

  × Command "nosuchcmd" not found
```

Everything after the command name becomes an argument of that command. Put pnpm's own options before the command name.

## Leaving out `exec`

If the command name does not clash with the name of a pnpm command or a script, you can leave out `exec`.

```console
$ pnpm prettier --version
3.10.1
```

## Environment variables and PATH

A command run by `pnpm exec` gets the project's name in the environment variable `PNPM_PACKAGE_NAME`. The project's `node_modules/.bin` is at the front of PATH.

```console
$ pnpm exec sh -c "echo \$PNPM_PACKAGE_NAME; which prettier"
hello
/home/alice/hello/node_modules/.bin/prettier
```

To pass shell syntax as it is, add `-c` (`--shell-mode`). The command string is then run by the shell.

```console
$ pnpm exec -c "echo \$PNPM_PACKAGE_NAME"
hello
```

In a workspace, `-r` runs the same command in every project ([`--filter` / `-r`: select the target projects](../workspace/filter.md)).
