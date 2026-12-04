# Changing and adding roots

The base directory in which ghq puts repositories is called the root. By default, `~/ghq` is the root. You can check the current root with `ghq root`.

```console
$ ghq root
/home/alice/ghq
```

Many people have probably been keeping repositories in `~/src` or `~/dev` since before they started using ghq. You can change the root, and you can also have more than one.

![ghq list, and ghq get when it checks whether a repository is already cloned, search all the roots. New clones go in the primary root](../images/roots.svg)

## Changing the root with `ghq.root`

ghq has no configuration file of its own; it reads the values that start with `ghq.` from the Git configuration. You write the root in `ghq.root`.

```console
$ git config --global ghq.root '~/src'
$ ghq root
/home/alice/src
```

A leading `~` is expanded to the home directory. Environment variables such as `$GOPATH` are not expanded, so write out the actual path instead.

**If you set `ghq.root`, `~/ghq` stops being a root.** Repositories already cloned in `~/ghq` no longer appear in `ghq list`, and if you run `ghq get` on the same repository, ghq clones it again into the new root. If you want to keep using `~/ghq`, include `~/ghq` in the roots with the method described next.

## Having several roots

If you add values with the `--add` option of `git config`, you can have several roots.

```console
$ git config --global --add ghq.root '~/go/src'
$ git config --global --add ghq.root '~/src'
```

`~/.gitconfig` then contains the following.

```ini
[ghq]
	root = ~/go/src
	root = ~/src
```

Of the several roots, the one written last becomes the primary root. A newly cloned repository is placed under the primary root. `ghq root` prints only the primary root, and `ghq root --all` prints all the roots, starting with the primary root.

```console
$ ghq root
/home/alice/src
$ ghq root --all
/home/alice/src
/home/alice/go/src
```

The roots other than the primary root serve as places to search for already-cloned repositories. Before cloning into the primary root, `ghq get` searches all the roots for the same repository and uses it if it finds one. `ghq list` also covers all the roots.

If you want to keep your existing `~/ghq` and place only new clones in `~/src`, write `~/ghq` first and `~/src` after it in `~/.gitconfig`.

## The environment variable `GHQ_ROOT`

The environment variable `GHQ_ROOT` takes precedence over the Git configuration. If you set `GHQ_ROOT`, ghq ignores both `ghq.root` and the per-URL roots and uses only the directories named in `GHQ_ROOT` as roots.

```console
$ GHQ_ROOT=/tmp/sandbox ghq root --all
/tmp/sandbox
```

You can use it when you want to try something without cluttering your usual root, or in CI where you do not want to modify the Git configuration. If you separate directories with `:`, you can pass several, and the first one becomes the primary root (on Windows, separate them with `;`).

## Per-URL roots

If you set `ghq.<url>.root`, you can place only the repositories that match a particular URL in a different root. Use this when you want to keep your work repositories apart. How to configure it is explained in [`ghq.<url>.root`: use separate roots for work and personal repositories](url-root.md). Per-URL roots are also included in the output of `ghq root --all`.
