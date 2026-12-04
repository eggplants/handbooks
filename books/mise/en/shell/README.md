# Shell integration

It is convenient that the version of `node` changes just because you ran `cd`, but it is also a little mysterious. The shell knows nothing about `mise.toml`. Something must be noticing that you changed directories and rewriting `PATH`.

mise does this in one of two ways: activation, which rewrites the environment at each prompt, and shims, which choose the version at the moment a command is called.

![Activation rewrites the shell's PATH, and a shim chooses the real executable each time it is called](../images/activate-vs-shims.svg)

## How activation works

In `eval "$(mise activate bash)"`, `mise activate bash` prints a script for the shell to load. The script does two things.

The first is to make the shell call `mise hook-env` just before it displays the prompt and just after you change directories. In bash, it uses `PROMPT_COMMAND` and a function that wraps `cd`. `mise hook-env` reads the config of the current directory and, if it has changed since the last time, prints a series of `export` and `unset` commands that rewrite `PATH` and the environment variables. The shell `eval`s that output.

The second is to define a shell function named `mise`. `mise shell` and `mise deactivate` need to rewrite the current shell's environment variables. The `mise` command, being a child process, cannot do that, so for these two only, the function takes the command's output and `eval`s it. For every other subcommand, the function passes the arguments straight to the `mise` command.

As a result, inside a project, the directories of the tools' real executables line up at the front of `PATH`.

```console
$ cd ~/src/hello
$ echo $PATH | tr ':' '\n' | head -4
/home/alice/.local/share/mise/installs/node/24/bin
/home/alice/.local/share/mise/installs/ripgrep/latest/.mise-bins
/home/alice/.local/share/mise/shims
/home/alice/.local/bin
```

When you type `node`, the shell runs the executable in the first directory directly. mise does not get in between.

`shims` on the third line is the location of shims, which the next page explains. By default, activation also adds this directory, after the tools' real executables. When you typed `node` outside a project and got a mise error rather than `command not found`, it was because this shim was called.

## Where activation does not work

Activation assumes that the shell displays a prompt. In situations like the following, `mise hook-env` is not called, so the environment does not switch.

- Inside shell scripts. A non-interactive shell does not read `~/.bashrc` and does not display a prompt.
- Programs launched by editors and IDEs. An editor keeps the environment it had when it started, and does not change `PATH` to fit the project you opened.
- CI and `cron`.

In these situations, use `mise exec` or shims.

| Method | When the environment is set | Suited to |
|---|---|---|
| `mise activate` | At each prompt and each `cd` | Interactive shells that you type into |
| shim | Each time a shim's command is called | Editors, IDEs, GUI applications |
| `mise exec` / `mise run` | When that command runs | Scripts, CI |

## Turning activation off

`mise deactivate` turns off activation in the current shell and undoes the changes that mise made to `PATH` and the environment variables. Activation is on again in a new shell, so to stop for good, delete the `mise activate` line from `~/.bashrc`.
