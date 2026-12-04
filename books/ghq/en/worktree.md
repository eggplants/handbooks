# `--bare` / `--clean-bare`: arrange worktrees side by side

To open several branches of one repository at the same time, you use Git worktrees (`git worktree`). However, ghq does not include the branch in the location, so an ordinary clone does not determine where the worktrees should go. If you use `--bare` or `--clean-bare`, which clone the repository as a bare repository, you can create a place for the worktrees.

![The differences in directory layout between an ordinary clone, --bare, and --clean-bare](images/bare-layouts.svg)

## `--bare`

With `--bare`, ghq clones the repository as a bare repository, which has no working tree. The directory name ends in `.git`.

```console
$ ghq get --bare Songmu/gitconfig
     clone https://github.com/Songmu/gitconfig -> /home/alice/ghq/github.com/Songmu/gitconfig.git
       git clone --recursive --bare https://github.com/Songmu/gitconfig /home/alice/ghq/github.com/Songmu/gitconfig.git
Cloning into bare repository '/home/alice/ghq/github.com/Songmu/gitconfig.git'...
Got the repo to the following:
/home/alice/ghq/github.com/Songmu/gitconfig.git
```

In `ghq list` it also appears with `.git`, as `github.com/Songmu/gitconfig.git`. When you remove it with `ghq rm` or update it with `-u`, add `--bare` and give the same name.

```console
$ ghq get -u --bare Songmu/gitconfig
$ ghq rm --bare Songmu/gitconfig
```

## `--clean-bare`

`--clean-bare` places the bare repository at `<repo>/.git`. The repository's directory name does not get `.git`, and you can arrange worktrees inside it.

```console
$ ghq get --clean-bare Songmu/prompter
     clone https://github.com/Songmu/prompter -> /home/alice/ghq/github.com/Songmu/prompter
       git clone --recursive --bare https://github.com/Songmu/prompter /home/alice/ghq/github.com/Songmu/prompter/.git
Cloning into bare repository '/home/alice/ghq/github.com/Songmu/prompter/.git'...
Got the repo to the following:
/home/alice/ghq/github.com/Songmu/prompter
$ cd ~/ghq/github.com/Songmu/prompter
$ git worktree add main
Preparing worktree (checking out 'main')
HEAD is now at 96fd2c4 Merge pull request #15 from Songmu/tagpr-from-v0.5.1
```

In `ghq list`, it appears as `github.com/Songmu/prompter`, the same as an ordinary clone. A worktree such as `main` is inside the repository's directory, so it does not appear in the list: once `ghq list` finds a repository, it does not descend into it.

If you give both `--bare` and `--clean-bare`, `--bare` is ignored with a warning.

## Updating a `--clean-bare` repository

After you create worktrees, a `--clean-bare` repository cannot be updated properly with `ghq get -u`. If you run it with `--clean-bare`, ghq tries to overwrite even the branches checked out in worktrees, and Git refuses. If you run it without that option, only `git fetch` runs and no branch is updated.

A bare repository has no setting (`remote.origin.fetch`) for bringing in the remote's branches. If you add this setting, you can update it with `git fetch` and `git pull`, the same as an ordinary repository.

```console
$ cd ~/ghq/github.com/Songmu/prompter
$ git config remote.origin.fetch '+refs/heads/*:refs/remotes/origin/*'
$ git fetch
$ cd main
$ git branch -u origin/main
$ git pull --ff-only
```

## Removing a repository with its worktrees

If a repository has linked worktrees, `ghq rm` removes them together with it. You can check what will be removed with `--dry-run`.

```console
$ ghq rm --dry-run Songmu/prompter
Would remove /home/alice/ghq/github.com/Songmu/prompter and its 1 linked worktree(s):
  /home/alice/ghq/github.com/Songmu/prompter/main
```
