# The output of `ghq list`

The output of `ghq list` has a simple form: one repository per line. Because of this form, you can pass the output as it is to `grep`, `fzf`, `xargs`, and even `ghq get` itself.

![The output of ghq list is narrowed down with fzf, and the chosen line is passed to cd](../images/list-pipe.svg)

## Relative and absolute paths

Without options, ghq prints paths relative to the root, sorted by name. With `-p` (`--full-path`), they become absolute paths.

```console
$ ghq list
github.com/junegunn/fzf
github.com/x-motemen/ghq
$ ghq list -p
/home/alice/ghq/github.com/junegunn/fzf
/home/alice/ghq/github.com/x-motemen/ghq
```

If you pass the output to another command and use it as a location, you should add `-p`. A relative path does not say which root the repository is under, so when there are several roots, putting `$(ghq root)/` in front of it gives the wrong location for repositories outside the primary root.

## Which repositories appear in the list

`ghq list` walks the directories under all the roots (the output of `ghq root --all`) and treats a directory as a repository if it has a VCS directory or file (`.git`, `.hg`, `.svn`, `_darcs`, `.pijul`, `.bzr`, Fossil's `.fslckout` and `_FOSSIL_`, and CVS's `CVS/Repository`). Once it finds a repository, it does not descend into it.

This way of walking determines what appears in the list.

- A repository you placed without using `ghq get` also appears if it is under a root.
- A repository inside a repository (a submodule, or a worktree created inside a repository) does not appear.
- If a symbolic link placed under a root points to a repository, that repository appears too.

You can also add a repository outside the root to the list with a symbolic link.

```console
$ ln -s ~/projects/mytool ~/ghq/github.com/alice/mytool
$ ghq list mytool
github.com/alice/mytool
```
