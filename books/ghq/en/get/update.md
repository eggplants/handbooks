# `-u` / `--update`: update repositories you have already cloned

A cloned repository falls behind its remote if you leave it alone. `ghq get` does nothing when you pass it a repository that is already cloned, but with `-u` (`--update`), it updates the repository in the way that suits its VCS.

## Updating a Git repository

What happens to a Git repository depends on whether it has a tracking branch (upstream).

- If there is a tracking branch, ghq runs `git pull --ff-only`. It then synchronizes the submodule URLs and updates the submodules.
- If there is no tracking branch (for example, when you cloned by specifying a tag), ghq runs only `git fetch`.

**If your local branch has commits of its own and cannot be fast-forwarded, the update of that repository stops with an error.** ghq does not merge, so changes from the remote are never merged into your local work behind your back.

## VCSs other than Git

For VCSs other than Git, ghq runs the following commands.

| VCS | Command run |
|---|---|
| Subversion | `svn update` |
| git-svn | `git svn rebase` |
| Mercurial | `hg pull --update` |
| Darcs | `darcs pull` |
| Pijul | `pijul pull` |
| Fossil | `fossil update` |
| Bazaar | `bzr pull --overwrite` |

## Updating all your local repositories at once

The output of `ghq list` works as input to `ghq get` as it is. If you pass it with `-u` and `-P`, you can update all your local repositories in parallel. The mechanism for passing repositories through standard input, and `-P`, are explained in [Getting many repositories through a pipe](../batch/README.md).

```console
$ ghq list | ghq get -u -P
    update /home/alice/ghq/github.com/Songmu/timeout
    update /home/alice/ghq/github.com/alice/hello
    update /home/alice/ghq/github.com/Songmu/gitconfig
    update /home/alice/ghq/github.com/x-motemen/ghq
/home/alice/ghq/github.com/alice/hello
/home/alice/ghq/github.com/Songmu/gitconfig
/home/alice/ghq/github.com/x-motemen/ghq
/home/alice/ghq/github.com/Songmu/timeout
```

The updates run in parallel, so the order of the lines changes from run to run. If some repository cannot be fast-forwarded, only that repository fails and the rest of the updates continue.

You can narrow down which repositories to update with the search terms and options of `ghq list`.

```console
$ ghq list x-motemen | ghq get -u -P
$ ghq list --vcs git | ghq get -u -P
```

## Excluding bare repositories

A repository cloned with `--bare` ([`--bare` / `--clean-bare`: arrange worktrees side by side](../worktree.md)) appears in `ghq list` with a name that ends in `.git`. If you pass this name to `ghq get` without `--bare`, ghq looks for a repository at the location with `.git` removed. If nothing is there, ghq ends up cloning the repository anew as an ordinary repository. If you use bare repositories, leave them out of the set you update in bulk.

```console
$ ghq list | grep -v '\.git$' | ghq get -u -P
```

To update only the bare repositories, pass them with `--bare`.

```console
$ ghq list | grep '\.git$' | ghq get -u -P --bare
```
