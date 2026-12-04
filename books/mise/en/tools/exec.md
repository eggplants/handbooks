# `mise exec` / `mise shell`: use tools temporarily

Sometimes you want to run something once with a different version, without going so far as to rewrite the config: for example, when you reproduce a bug report on an older version, or check whether the tests pass on a newer one.

## `mise exec`: run a single command

`mise exec` runs the command after `--` with tools on `PATH` and environment variables set. If you pass no tools as arguments, it follows the config file.

```console
$ mise exec -- jq --version
jq-1.7
```

If you pass a tool and a version, that version is used instead of the request in the config. If it is not installed, it is installed on the spot. `x` is an alias of `exec`.

```console
$ mise x jq@1.6 -- jq --version
mise by @jdx – installing 1 tool
mise ✓ jq@1.6  761ms  jq-linux64
mise ████████████████ 1/1 · installed 1 tool in 762ms
jq-1.6
```

The config file does not change, so the next time you run `mise exec -- jq --version`, you are back on 1.7. The 1.6 you tried stays installed.

```console
$ mise ls jq
jq  1.6
jq  1.7  ~/src/api/mise.toml  1.7
```

`mise exec` suits places where shell integration is not set up. For commands called from shell scripts, CI, or `cron`, putting `mise exec --` in front gives you the project's tools and environment variables. To run several commands in a row, pass them to `sh -c`.

```console
$ mise exec -- sh -c "which node jq"
/home/alice/.local/share/mise/installs/node/22/bin/node
/home/alice/.local/share/mise/installs/jq/1.7/jq
```

## `mise shell`: switch only in the current shell

When you have integrated mise with your shell, `mise shell` lets you switch versions for the lifetime of that shell only.

```console
$ cd ~/src/api
$ node --version
v22.23.5
$ mise shell node@24
$ node --version
v24.22.3
```

`mise shell` sets the environment variable `MISE_NODE_VERSION` in the current shell. In the third column of `mise ls --current`, this variable appears in place of a config file.

```console
$ mise ls --current node
node  24.22.3  MISE_NODE_VERSION=24.22.3  24.22.3
```

To undo it, add `--unset`. Closing the shell also undoes it.

```console
$ mise shell --unset node
$ node --version
v22.23.5
```

`mise shell` does not work unless you have integrated mise with your shell, because changing the current shell's environment variables has to go through the shell function that `mise activate` defines. If you run it in a shell that is not integrated, you get the error `mise is not activated in this shell session.`

## `mise en`: open a shell with the environment set up

`mise en` starts a new shell with the current directory's tools and environment variables set. Use it when you do not want to integrate mise with your shell but want to work in that project for a while. Changing directories inside this shell does not change the environment, and `exit` takes you back to the original shell.

The three are used as follows.

| Method | Scope | Suited to |
|---|---|---|
| `mise exec -- <command>` | That command and its child processes | Scripts, CI, one-off checks |
| `mise shell <tool>@<version>` | The current shell | Using another version for a while in a shell that is already integrated |
| `mise en` | The newly opened shell | Working in the project's environment without integrating mise |
