# `ghq rm`: remove clones you no longer need

Repositories you cloned just to try out pile up if you leave them alone. `ghq rm` removes a local repository together with its directory.

```console
$ ghq rm x-motemen/ghq
Remove /home/alice/ghq/github.com/x-motemen/ghq? [y/N]: y
Removed /home/alice/ghq/github.com/x-motemen/ghq
```

Before removing, ghq asks for confirmation. If you answer `y`, it removes the repository; if you answer anything else, it exits without doing anything.

**`ghq rm` does not check whether there are uncommitted changes or unpushed commits.** If you answer `y` to the confirmation, those are removed along with the repository. If you are unsure whether it is safe to remove a repository, check it with `git status` first.

## How to write names

Names are written the same way as for `ghq create`. If you omit the owner, ghq fills in your own username, so `ghq rm hello` refers to `github.com/alice/hello`. Specify other people's repositories as `<owner>/<repo>`, and repositories outside github.com as `<host>/<owner>/<repo>`.

If you list several names, ghq asks for confirmation for each one before removing it.

## Checking before you remove

With `--dry-run`, ghq shows only the location it would remove, without removing anything.

```console
$ ghq rm --dry-run x-motemen/ghq
Would remove /home/alice/ghq/github.com/x-motemen/ghq
```

## Worktrees and bare repositories

If the repository has linked Git worktrees, `ghq rm` removes the worktrees together with it. The confirmation before removal also shows the locations of the worktrees. If you specify a worktree itself under the root, ghq removes it with `git worktree remove` and also unregisters it from the original repository.

When you remove a bare repository (one that appears in the list with a name ending in `.git`), add `--bare`.

```console
$ ghq rm --bare Songmu/gitconfig
```
