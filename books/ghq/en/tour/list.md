# `ghq list`: pick a repository and move into it

`ghq list` prints the repositories under the root, one per line.

```console
$ ghq list
github.com/junegunn/fzf
github.com/peco/peco
github.com/x-motemen/ghq
gitlab.com/alice/dotfiles
```

The output consists of paths relative to the root, sorted by name. With `-p` (`--full-path`), you get absolute paths.

```console
$ ghq list -p
/home/alice/ghq/github.com/junegunn/fzf
/home/alice/ghq/github.com/peco/peco
/home/alice/ghq/github.com/x-motemen/ghq
/home/alice/ghq/gitlab.com/alice/dotfiles
```

If you pass an argument, ghq prints only the repositories that contain that string.

```console
$ ghq list fzf
github.com/junegunn/fzf
```

## How the list is built

ghq does not store a record of your clones anywhere. Each time you run `ghq list`, it walks the directories under the root and treats any directory that has a VCS directory such as `.git` as a repository. So a repository you placed without using `ghq get` still shows up in the list if it is under the root. Conversely, if you delete a repository under the root with `rm -rf`, it also disappears from the list.

Repositories you cloned with `git clone` into places such as `~/src` before you started using ghq are outside the root, so they do not appear in the list. You can move them under the root with `ghq migrate` ([`ghq migrate`: move clones in from outside the root](../migrate.md)).

## Choosing and moving

If you pass the output of `ghq list -p` to a filtering tool such as fzf, you can pick a repository from the list and move into it.

```console
$ cd "$(ghq list -p | fzf)"
```

[Picking a repository with `fzf` and moving into it](../list/fzf.md) covers shell functions and key bindings.
