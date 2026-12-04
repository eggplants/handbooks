# `-l` / `--look`: open a shell in a repository after getting it

After you fetch a repository, you usually look inside it right away. With `-l` (`--look`), ghq starts a shell in the repository's directory after it finishes getting the repository.

```console
$ ghq get -l x-motemen/ghq
     clone https://github.com/x-motemen/ghq -> /home/alice/ghq/github.com/x-motemen/ghq
       git clone --recursive https://github.com/x-motemen/ghq /home/alice/ghq/github.com/x-motemen/ghq
Cloning into '/home/alice/ghq/github.com/x-motemen/ghq'...
Got the repo to the following:
/home/alice/ghq/github.com/x-motemen/ghq
$ pwd
/home/alice/ghq/github.com/x-motemen/ghq
$ exit
$ pwd
/home/alice
```

The shell it starts is the one named by the environment variable `SHELL`; if `SHELL` is not set, ghq uses `/bin/sh` (on Windows, the shell named by the environment variable `COMSPEC`). Because it is a newly started shell, `exit` takes you back to your original shell and your original directory. If you add `-l` for a repository that is already cloned, ghq starts a shell in the same way.

## The environment variable `GHQ_LOOK`

In a shell that ghq started, the environment variable `GHQ_LOOK` holds the repository's relative path.

```console
$ echo "$GHQ_LOOK"
github.com/x-motemen/ghq
```

If you test this variable in your shell configuration file, you can tell whether ghq started the shell. With bash, for example, you can show the repository name in the prompt.

```sh
# ~/.bashrc
if [ -n "$GHQ_LOOK" ]; then
  PS1="[$GHQ_LOOK] $PS1"
fi
```

## Moving in the current shell

`-l` starts a child shell, so the current directory of the original shell does not change. If you want to move in your current shell, pass the path that `ghq get` writes to standard output to `cd`.

```console
$ cd "$(ghq get x-motemen/ghq)"
```

## The `ghq look` command

Older articles sometimes mention a `ghq look` command that starts a shell in a local repository. `ghq look` was removed in 0.99.0, and only the `--look` option of `ghq get` remains.
