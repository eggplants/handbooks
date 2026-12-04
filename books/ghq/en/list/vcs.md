# `--vcs`: list repositories by VCS

With `--vcs`, ghq prints only the repositories of the VCS you specify. Use the same names as `ghq get --vcs` (such as `git`, `hg`, `svn`, `git-svn`, `darcs`, `pijul`, `fossil`, and `bzr`).

```console
$ ghq list --vcs hg
hg.example.com/alice/tool
```

Use this when you want to process repositories by VCS. For example, you can update only the Git repositories in one go.

```console
$ ghq list --vcs git | ghq get -u -P
```

git-svn repositories also have a `.git`, so they are included in the list for `--vcs git`. To select only git-svn repositories, use `--vcs git-svn`.

If you pass an unknown name, ghq does not report an error; it prints nothing. A mistyped name is hard to notice, so take care.
