# Getting many repositories through a pipe

When you set up a new machine, or when you want to read through all the repositories of an organization, you end up fetching dozens of repositories at once. That is too many to run `ghq get` on one at a time.

When you run `ghq get` without arguments, it reads the repositories to get from standard input, one per line. Any command that prints repository URLs or names, one per line, can be placed in front of `ghq get`.

![The output of various commands is piped to ghq get -P, which gets the repositories in parallel](../images/stdin-pipe.svg)

```console
$ printf '%s\n' x-motemen/ghq junegunn/fzf peco/peco | ghq get -P
```

Each line of standard input is treated like one argument. It can be a URL, `<host>/<owner>/<repo>`, or `<owner>/<repo>`.

## `-P`: get in parallel

When you get many repositories, you should add `-P` (`--parallel`). It gets up to six at the same time. It also works when you list several repositories as arguments.

With `-P`, even if some repository fails along the way, ghq logs the error and continues with the rest. Without it, ghq stops at the first repository that fails. With `-P`, ghq also does not show the output of the VCS commands (ghq's own log is still shown).

## Watch out for blank lines

A blank line is also read as a repository name and causes an error. If your input can contain blank lines, insert `grep .` to remove them.

```console
$ printf 'x-motemen/ghq\n\nSongmu/gitconfig\n' | ghq get -P
    exists /home/alice/ghq/github.com/x-motemen/ghq
/home/alice/ghq/github.com/x-motemen/ghq
    exists /home/alice/ghq/github.com/Songmu/gitconfig
/home/alice/ghq/github.com/Songmu/gitconfig
     error failed to get "": not a valid repository: https://github.com/alice/
```
