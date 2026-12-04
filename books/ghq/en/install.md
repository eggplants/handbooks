# Installation

ghq runs on Linux, macOS, and Windows. The official releases include amd64 and arm64 executables for each of the three operating systems, and the major package managers also have packages. Pick the one you already use day to day.

## Homebrew

```console
$ brew install ghq
```

Installing with Homebrew also installs completions for bash, zsh, and fish.

## `mise`

```console
$ mise use -g ghq
```

With `-g`, ghq is recorded in mise's global configuration, so you can use it from any directory.

## Scoop

```console
$ scoop install ghq
```

## Go

```console
$ go install github.com/x-motemen/ghq@latest
```

This builds from source, so you need Go 1.26 or later. If you install from a release executable or another package manager, you do not need Go.

## Other methods

| Environment | Command |
|---|---|
| Void Linux | `xbps-install -S ghq` |
| GNU Guix | `guix install ghq` |
| conda | `conda install -c conda-forge go-ghq` |
| asdf | `asdf plugin add ghq`, then `asdf install ghq latest` |
| Nix | `nix profile install nixpkgs#ghq` |

You can also download the zip that matches your OS and CPU from the GitHub releases page (<https://github.com/x-motemen/ghq/releases>). Put the `ghq` executable from the zip in a directory on your PATH, and it is ready to use. The zip also contains completion files for bash and zsh.

## Checking the installation

```console
$ ghq --version
ghq version 1.12.0 (rev:2db7c02)
$ ghq root
/home/alice/ghq
```

`ghq root` prints the root, the directory where repositories are kept. The root directory does not have to exist yet; ghq creates it the first time you run `ghq get`.

If you want to keep repositories somewhere other than `~/ghq`, set the root before your first `ghq get` ([Changing and adding roots](root/README.md)). If you change it later, the repositories you cloned until then are left outside the new root.

## Shell completion

If you installed ghq by any means other than Homebrew, the completion files are in the `misc/` directory of the ghq repository. For bash, put `misc/bash/_ghq` in the location where bash loads completions; do the same with `misc/zsh/_ghq` for zsh and `misc/fish/ghq.fish` for fish.

## VCS commands

ghq leaves cloning and updating to the commands of each version control system (VCS). To work with Git repositories, you need `git` on your PATH, and for Mercurial repositories, you need `hg`. You do not need to install the commands for VCSs you do not use.

| VCS | Command used |
|---|---|
| Git | `git` |
| Subversion | `svn` |
| git-svn | `git` (`git svn`) and `svn` |
| Mercurial | `hg` |
| Darcs | `darcs` |
| Pijul | `pijul` |
| Fossil | `fossil` |
| Bazaar | `bzr` |

The Git version you need depends on the feature. The per-URL settings (`ghq.<url>.root` and `ghq.<url>.vcs`) are read with `git config --get-urlmatch`, so they require Git 1.8.5 or later. To use Git's `clone.defaultRemoteName` setting when cloning, you need Git 2.30 or later.
