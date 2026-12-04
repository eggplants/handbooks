# `--from` / `--adopt`: build a machine from a repository

So far, you have run `mise bootstrap` on a machine that already has the config file. A new machine does not have that config file, so you first need to fetch the config. `mise bootstrap` accepts a repository URL and can fetch and apply in one go.

There are two ways to pass it, and they differ in what the fetched repository becomes on that machine.

![--from fetches the repository and applies it once. --adopt makes the repository's contents the machine's own config.](../images/from-vs-adopt.svg)

| Option | Contents of the repository | Where the fetched files go | Afterward |
|---|---|---|---|
| `--from <URL>` | `mise.toml` and the files it uses (a bootstrap project) | `~/.local/share/mise/bootstrap-repo` | The global config does not change. Run it again with `--update` to apply new commits |
| `--adopt <URL>` | The global config itself (`config.toml` and so on) | Placed in `~/.config/mise` as a Git checkout | From then on, every mise command reads it |
| `--adopt <URL>` | A setup repository (one created with `mise dot origin set`) | The location where mise keeps its history. The files are put back in their places | From then on, you exchange changes by syncing |

`--adopt` tells whether a repository is a setup repository by whether it contains `.mise-history/format.toml`.

## `--from`: borrow a config and apply it

Use `--from` for a repository that you do not want to make your own config but do want to apply. A typical case is a development machine setup that a team maintains.

Here, you apply to `desktop` the dotfiles repository that you created in [`mise dot apply`: deploy from a repository](../dotfiles/deploy.md). This repository has `[dotfiles]` in its `mise.toml`, so you can use it as a bootstrap project as it is.

A `--dry-run` before anything has been fetched just displays the clone command and stops, because the config to apply is unknown until the repository is fetched.

```console
$ mise bootstrap --from /srv/git/dotfiles.git --dry-run
Would run: git clone /srv/git/dotfiles.git ~/.local/share/mise/bootstrap-repo
```

Add `--only dotfiles` to apply only the dotfiles part.

```console
$ mise bootstrap --from /srv/git/dotfiles.git --only dotfiles
Cloning into '/home/alice/.local/share/mise/bootstrap-repo'...
done.
mise bootstrap: dotfiles
mise files: copied ~/.local/share/mise/bootstrap-repo/git/aliases to ~/.config/git/aliases
mise files: created symlink ~/.config/nvim -> ~/.local/share/mise/bootstrap-repo/nvim
mise files: rendered ~/.local/share/mise/bootstrap-repo/ssh/config.tmpl to ~/.ssh/config
mise files: applied ~/.config/git/aliases, ~/.config/nvim, ~/.ssh/config
mise bootstrap: dotfile edits
mise edits: applied ~/.profile (line:editor), ~/.config/git/config (block:aliases)
```

(The line of notice about `config.local.toml` is omitted.)

The repository was cloned to `~/.local/share/mise/bootstrap-repo`, and the dotfiles were deployed using that as the source. The symbolic link points into that checkout.

```console
$ ls ~/.local/share/mise/bootstrap-repo
git
mise.toml
nvim
ssh
$ ls -l ~/.config/nvim | cut -d" " -f9-
21:30 /home/alice/.config/nvim -> /home/alice/.local/share/mise/bootstrap-repo/nvim
```

`mise bootstrap` trusts the config of the repository you pass for the duration of that run. You do not need to run `mise trust` first. In exchange, read the contents of the repository before you run it.

When new commits arrive in the repository, run it again with `--update`.

```console
$ mise bootstrap --from /srv/git/dotfiles.git --only dotfiles --update
Already up to date.
mise bootstrap: dotfiles
mise files: all files are applied
mise bootstrap: dotfile edits
mise edits: all edits are applied
```

To specify a branch or tag, add `?ref=` to the URL (`'https://github.com/acme/workstation.git?ref=v1'`).

While you apply with `--from`, the machine's global config is still loaded. If the global config has `[bootstrap.packages]`, it is applied as well.

## `--adopt`: make the config your own

`--adopt` makes the repository this machine's own config. Use it to carry your own config between your own machines.

When you pass a setup repository, mise behaves as it did for `desktop` in [`mise dot origin` / `mise dot sync`: share between machines](../dotfiles/sync.md), in this order.

1. Fetches the repository and puts it in the history location
2. Puts the tracked files back in their places
3. Remembers that repository as the partner for later syncs
4. Runs `mise bootstrap` with the restored config

On `desktop`, the contents of `~/.bashrc` conflicted at the second step, and it did not get as far as the fourth. If you run `mise bootstrap` after resolving the conflict, the rest is carried out.

You can pass a GitHub repository in the form `owner/repository`, as in `mise bootstrap --adopt alice/setup`.

On the next page, [Setting up a new machine from scratch](../recipes/new-machine.md), you run `--adopt` through to the end on a machine with nothing installed.

## When a new machine has no Git

Fetching a repository requires `git`, and an SSH URL requires `ssh` as well. If the new machine lacks them, mise asks whether it may install them with that machine's package manager. With `--yes`, it installs them without asking. Writing `git` in the repository's `[bootstrap.packages]` does not help here, because mise cannot read that declaration until it has fetched the repository.
