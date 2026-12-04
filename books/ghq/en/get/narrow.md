# Limiting the branches and history you clone

Normally, `ghq get` clones a whole repository with `git clone --recursive`. It downloads every branch and the full history, plus the submodules. If you only want to read a repository, or only want the source of a particular release, you do not need all of that. The following options reduce what is downloaded.

| Option | Effect |
|---|---|
| `-b`, `--branch` | Specifies the branch or tag to clone |
| `--shallow` | Clones only the latest commit |
| `--partial` | Makes a partial clone (`blobless` or `treeless`) |
| `--no-recursive` | Does not clone submodules |

## `-b`: specify a branch or tag

With `-b` (`--branch`), you can specify the branch or tag to clone. Writing it after an `@` at the end of the URL has the same effect.

```console
$ ghq get Songmu/gitconfig@v0.2.2
     clone https://github.com/Songmu/gitconfig -> /home/alice/ghq/github.com/Songmu/gitconfig
       git clone --branch v0.2.2 --single-branch --recursive https://github.com/Songmu/gitconfig /home/alice/ghq/github.com/Songmu/gitconfig
```

For Git, ghq also adds `--single-branch`, so it gets only the branch you specified. If you specify a tag, ghq checks out the commit of that tag in a detached HEAD state.

With Mercurial, you specify a branch; with Pijul, a channel. With Subversion and git-svn, ghq checks out `branches/<branch>`. You cannot specify a branch with Darcs, Fossil, or Bazaar.

Specifying a branch does not change the location, so you cannot place different branches of the same repository side by side. If you want several branches open at once, use Git worktrees ([`--bare` / `--clean-bare`: arrange worktrees side by side](../worktree.md)).

## `--shallow` / `--partial`: reduce the history

`--shallow` clones only the latest commit (with Git, `git clone --depth 1`). It saves disk space and time, but you cannot trace the history before that commit. The README cautions that you cannot push to a remote from a shallow clone. It is the safe choice for repositories you only read.

For VCSs other than Git, Subversion checks out with `--depth immediates`, Darcs gets with `--lazy`, and git-svn imports only the latest revision. With Mercurial, Pijul, Fossil, and Bazaar, ghq clones normally even if you add `--shallow`.

`--partial` makes a Git partial clone. If you specify `blobless`, ghq adds `--filter=blob:none`, so Git gets the contents of files only when they are needed. If you specify `treeless`, ghq adds `--filter=tree:0`, so Git gets directory information as well as file contents only when they are needed. Both get the entire commit history, so you can follow the history with `git log`.

## `--no-recursive`: skip submodules

With `--no-recursive`, ghq does not get submodules. If you add it together with `-u`, ghq does not update submodules during the update either.
