# `ghq create`: create a new repository under the root

When you start writing a new tool, it is hard to decide where to run the first `git init`. If you plan to publish it eventually as `github.com/alice/newtool`, creating it in ghq's location from the start saves you the trouble of moving it later. `ghq create` makes a directory in that location and runs `git init`.

```console
$ ghq create newtool
       git init
Initialized empty Git repository in /home/alice/ghq/github.com/alice/newtool/.git/
/home/alice/ghq/github.com/alice/newtool
```

The last line is the path of the repository that was created, and only this line goes to standard output. If you want to move into the repository right after creating it, capture it with command substitution.

```console
$ cd "$(ghq create newtool)"
```

You write names the same way as for `ghq get`, and you can omit the host and the owner. However, when you omit the owner, ghq fills in your own username regardless of the `ghq.completeUser` setting ([How the owner and host are filled in](get/owner.md)).

If a non-empty directory already exists where the repository would be created, ghq reports an error. If the directory is empty, ghq uses it as it is.

```console
$ ghq create hello
     error directory "/home/alice/ghq/github.com/alice/hello" already exists and not empty
```

## Specifying the VCS

For a repository on github.com, `ghq create` creates a Git repository. For other hosts, it tries to decide the VCS with the same detection as `ghq get` ([VCS detection and `--vcs`](get/vcs.md)) and queries the remote. But the repository you are about to create does not yet exist on the remote, so detection tends to fail.

```console
$ ghq create git.example.com/alice/tool
     error unsupported VCS, url=https://git.example.com/alice/tool: Get "https://git.example.com/alice/tool?go-get=1": dial tcp: lookup git.example.com on 127.0.0.53:53: no such host
```

If you specify the VCS with `--vcs`, ghq creates the repository with that VCS without detection.

```console
$ ghq create --vcs git gitlab.com/alice/dotfiles
       git init
Initialized empty Git repository in /home/alice/ghq/gitlab.com/alice/dotfiles/.git/
/home/alice/ghq/gitlab.com/alice/dotfiles
```

The VCSs you can use with `ghq create` and the commands ghq runs are as follows. You cannot create repositories with Subversion or git-svn.

| `--vcs` | Command run |
|---|---|
| `git` | `git init` (`git init --bare` with `--bare`) |
| `hg` | `hg init` |
| `darcs` | `darcs init` |
| `pijul` | `pijul init` |
| `fossil` | `fossil init .fossil` and `fossil open .fossil` |
| `bzr` | `bzr init` |

If you always use the same VCS on a given host, set `ghq.<url>.vcs`. Without adding `--vcs`, you can skip detection in both `ghq get` and `ghq create`.

## Creating a bare repository

With `--bare`, ghq creates a bare repository. The directory name ends in `.git`.

```console
$ ghq create --bare newtool
       git init --bare
Initialized empty Git repository in /home/alice/ghq/github.com/alice/newtool.git/
/home/alice/ghq/github.com/alice/newtool.git
```

## Creating the remote repository

`ghq create` creates only the local repository and creates nothing on the remote. If you use the GitHub CLI, run the following in the directory you created to create a repository on GitHub and register it as `origin`.

```console
$ gh repo create alice/newtool --private --source=. --remote=origin
```
