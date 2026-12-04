# `ghq migrate`: move clones in from outside the root

Repositories you cloned before you started using ghq are scattered outside the root. Cloning them again would put them all in order, but branches that exist only locally and uncommitted changes would not survive. `ghq migrate` moves the directory itself to the location determined for it under the root.

![A repository outside the root is moved, contents and all, to the location determined by its remote URL](images/migrate.svg)

```console
$ ghq migrate ~/old/mytool
Migrate /home/alice/old/mytool to /home/alice/ghq/github.com/alice/mytool? [y/N]: y
/home/alice/ghq/github.com/alice/mytool
```

The destination is determined by the repository's remote URL. For Git, ghq uses the URL of `origin`, and if there is no `origin`, it uses the first remote it finds. In this example, `origin` was `git@github.com:alice/mytool.git`, so the repository was moved to `github.com/alice/mytool`. For VCSs other than Git, ghq also reads the remote URL, using each VCS's own method.

With `-y`, ghq skips the confirmation. With `--dry-run`, ghq only shows the destination without moving anything.

```console
$ ghq migrate --dry-run ~/old/mytool
Would migrate /home/alice/old/mytool to /home/alice/ghq/github.com/alice/mytool
```

## What cannot be moved

In the following cases, `ghq migrate` stops with an error and moves nothing.

- No remote is configured.
- A directory already exists at the destination.
- The repository is already at its determined location.
- The directory is a Git worktree or a submodule (`.git` is a file rather than a directory). Moving it by itself would break its link to the original repository.

If the repository you move has linked worktrees, run `git worktree repair` after the move to bring the worktrees' references in line with the new location.

If the destination is on a different file system, renaming the directory is not enough to move it. In that case, ghq copies the directory and then deletes the original.

## Moving many at once

To move scattered repositories in bulk, pass them one at a time in a shell loop. First check the destinations with `--dry-run`, then move them with `-y`.

```console
$ for dir in ~/old/*/; do ghq migrate --dry-run "$dir"; done
$ for dir in ~/old/*/; do ghq migrate -y "$dir"; done
```

A directory with no remote causes an error, but the loop moves on to the next directory.
