# The idea behind `ghq`

ghq is a command-line tool for managing clones of remote repositories. It was created by motemen, and development continues in the x-motemen organization's repository (<https://github.com/x-motemen/ghq>). It is a single executable written in Go, released under the MIT license.

## Deciding the clone destination from the URL

In one sentence, ghq clones a repository into a directory determined by the URL it receives. When you pass a URL to `ghq get`, ghq works out the destination from the URL's host and path and runs `git clone`.

```console
$ ghq get https://github.com/x-motemen/ghq
     clone https://github.com/x-motemen/ghq -> /home/alice/ghq/github.com/x-motemen/ghq
       git clone --recursive https://github.com/x-motemen/ghq /home/alice/ghq/github.com/x-motemen/ghq
Cloning into '/home/alice/ghq/github.com/x-motemen/ghq'...
Got the repo to the following:
/home/alice/ghq/github.com/x-motemen/ghq
```

ghq removes `https://` from the URL and lays out the rest as nested directories under the root. The root is the base directory in which ghq puts repositories; unless you configure it, ghq uses `~/ghq`.

![The host, owner, and repository name in the URL become the directory levels, unchanged](images/url-to-path.svg)

The clone destination has the form `<root>/<host>/<owner>/<repo>`. However many repositories you clone, the clones under the root always form a tree divided by host and owner.

```text
~/ghq
├── github.com
│   ├── junegunn
│   │   └── fzf
│   ├── peco
│   │   └── peco
│   └── x-motemen
│       └── ghq
└── gitlab.com
    └── alice
        └── dotfiles
```

This layout follows the same idea as the way Go used to keep source code in `$GOPATH/src/github.com/...`. The ghq README also describes this behavior as working "like `go get` does."

## What changes when the URL decides the location

Once there is a single rule for where a repository goes, several of the chores around cloning disappear.

- You do not have to think about where to put a repository each time you clone one.
- The URL and the location match up. If you are in `~/ghq/github.com/x-motemen/ghq`, that repository lives at `https://github.com/x-motemen/ghq`. Conversely, from a URL you can tell where the clone is on your machine.
- You do not clone the same repository twice. `ghq get` does nothing to a repository that is already cloned.
- You can list the repositories you have. `ghq list` prints the repositories under the root one per line, so you can combine it directly with `grep` or `fzf`.

This is not limited to GitHub repositories. ghq handles repositories on other hosts, and repositories in version control systems other than Git, in the same way. What it supports is covered in [Hosts other than GitHub](get/hosts.md) and [VCS detection and `--vcs`](get/vcs.md).

## Subcommands

ghq's features are divided among six subcommands.

| Command | What it does |
|---|---|
| `ghq get` | Clones a repository. Does nothing if it is already cloned (with `-u`, it updates the repository) |
| `ghq list` | Lists the repositories you have locally |
| `ghq root` | Shows the root |
| `ghq create` | Creates a new repository under the root |
| `ghq rm` | Removes a local repository |
| `ghq migrate` | Moves a repository outside the root to the location determined for it under the root |

`ghq clone` is an alias for `ghq get` and works the same way.
