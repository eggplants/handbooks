# VCS detection and `--vcs`

For a repository on github.com, ghq uses Git without any detection. For other hosts, the URL alone does not reveal the VCS, so ghq detects it by several methods before cloning.

## Supported VCSs

The VCSs that ghq supports and the names you pass to the `--vcs` option are as follows.

| VCS | Name to pass to `--vcs` |
|---|---|
| Git | `git`, `github` |
| Subversion | `svn`, `subversion` |
| git-svn | `git-svn` |
| Mercurial | `hg`, `mercurial` |
| Darcs | `darcs` |
| Pijul | `pijul` |
| Fossil | `fossil` |
| Bazaar | `bzr`, `bazaar` |

A CVS working copy appears in `ghq list`, but ghq cannot get or update it.

## The order of detection

For the following hosts, the host name alone decides the VCS.

| Host | VCS |
|---|---|
| github.com, gist.github.com | Git |
| hub.darcs.net | Darcs |
| nest.pijul.com | Pijul |
| chiselapp.com | Fossil |

For all other hosts, ghq checks the following in order and uses the first VCS that applies.

1. The Git setting `ghq.<url>.vcs`
2. The URL scheme: `git://` or `git+ssh://` means Git, `svn://` or `svn+ssh://` means Subversion, and `bzr://` means Bazaar
3. Subversion, if the host name starts with `svn.` and `svn info` succeeds
4. Git, if the URL starts with `ssh://git@` (including SCP-style URLs)
5. Fossil, if the host is fossil-scm.org or sqlite.org
6. Git, if `git ls-remote` succeeds
7. The VCS and repository named in the `go-import` meta tag, if the page retrieved with `?go-get=1` appended to the URL has one
8. Mercurial, if `hg identify` succeeds
9. Subversion, if `svn info` succeeds

If none of them applies, ghq stops with an `unsupported VCS` error. Steps 3 and 6 through 9 query the remote, so it can take a while before one of them applies. This detection never selects git-svn, so you must always specify it when you want to clone with git-svn.

## Specifying the VCS with `--vcs`

With `--vcs`, ghq clones with the VCS you specify, without detection.

```console
$ ghq get --vcs git-svn https://svn.example.com/proj/repo
```

The names you can pass are those in the table in "Supported VCSs". If you pass an unknown name, ghq stops with an error without doing anything.

```console
$ ghq get --vcs foo x-motemen/ghq
     error unknown VCS "foo"
```

`--vcs` is used only when you make a new clone. When you update an already-cloned repository with `-u`, ghq detects the VCS from the VCS directory in the local repository, such as `.git` or `.hg`.

## Fixing the VCS with `ghq.<url>.vcs`

If a host always uses the same VCS, as with a company-internal host, set `ghq.<url>.vcs`. This skips the queries used for detection, and you do not have to add `--vcs` every time.

```ini
[ghq "https://git.example.com/"]
	vcs = git
```

URLs are matched the same way as for `ghq.<url>.root`, following the rules of Git's `git config --get-urlmatch` ([`ghq.<url>.root`: use separate roots for work and personal repositories](../root/url-root.md)). For the value, use the same names as for `--vcs`.
