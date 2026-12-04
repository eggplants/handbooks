# Setting up a new machine from scratch

A new machine has arrived. The OS is installed, but it has none of your editor config, none of your usual commands, and none of the repositories you work in. On the old machine, you sent the tracked files and the `[bootstrap]` declarations to the setup repository. Using that, you recreate your old environment with two commands.

This recipe assumes the config that you built on `laptop` in the [dotfiles](../dotfiles/README.md) and [bootstrap](../bootstrap/README.md) chapters. The new machine is named `newbox`, and its OS is the same Ubuntu 24.04. `git`, `curl`, and `sudo` are installed.

## Installing `mise`

```console
$ curl -fsSL https://mise.run | MISE_VERSION=v2026.11.14 sh
$ mise --version
2026.11.14 linux-x64 (2026-11-24)
```

Here, `MISE_VERSION` was passed to match the version this book covers. If you do not pass it, the latest stable release is installed. The install script puts the executable at `~/.local/bin/mise`. If `~/.local/bin` is not on `PATH`, add it for the duration of this shell (`export PATH="$HOME/.local/bin:$PATH"`).

If you use a private repository, authenticate to its host now. Either put your SSH key in place or, for GitHub, use `gh` once without writing it in the config, with `mise exec gh@latest -- gh auth login`.

## Checking what will happen

Pass the setup repository to `--adopt` and add `--dry-run`. The new machine also has an initial `~/.bashrc`, so decide to take the repository's version and add `--take-remote-all` as well.

```console
$ mise bootstrap --adopt /srv/git/setup.git --take-remote-all --dry-run
```

The output has three parts. First comes an explanation of how syncing works. Next comes the list of files that will be restored.

```console
Path                        Action  Group
~/.config/mise/config.toml  create  configuration
~/.bashrc                   write   home/.bashrc
Dry run: nothing was changed.
```

Last comes what would happen if you ran `mise bootstrap` with the restored config.

```console
mise bootstrap: system packages
sudo env DEBIAN_FRONTEND=noninteractive apt-get update
sudo env DEBIAN_FRONTEND=noninteractive apt-get install -y -- tmux jq tree
mise bootstrap: repos
git clone /srv/git/dotfiles.git /home/alice/src/dotfiles
git clone /srv/git/hello.git /home/alice/src/hello
mise bootstrap: post-repos hooks
sh -o errexit -c 'mise trust ~/src/dotfiles && mise -C ~/src/dotfiles dot apply --yes'
mise bootstrap: dotfiles
mise files: all files are applied
mise bootstrap: shell activation
edit ~/.bash_profile (block:activate)
edit ~/.bashrc (block:activate)
mise bootstrap: tools
mise node@24.22.3  ⇢ would install
mise hint 3 system package(s) from [bootstrap.packages] are missing. Install them with mise bootstrap packages apply
mise bootstrap: running `bootstrap` task
[bootstrap] $ node --version
```

What you declared on `laptop` is lined up in the order you saw in the [bootstrap](../bootstrap/README.md) chapter: three packages, two repositories, the hook, the shell setup, Node.js, and finally the `bootstrap` task.

## Applying

Remove `--dry-run`, add `--yes` to skip the confirmations, and run it.

```console
$ mise bootstrap --adopt /srv/git/setup.git --take-remote-all --yes
~/.config/mise/config.toml  create  configuration
~/.bashrc                   write   home/.bashrc
Wrote 2 file(s) from /srv/git/setup.git.
mise bootstrap: system packages
mise $ sudo env DEBIAN_FRONTEND=noninteractive apt-get update
Reading package lists...
mise $ sudo env DEBIAN_FRONTEND=noninteractive apt-get install -y -- tmux jq tree
Reading package lists...
Building dependency tree...
Reading state information...
The following additional packages will be installed:
  libevent-core-2.1-7t64 libjq1 libonig5 libutempter0
The following NEW packages will be installed:
  jq libevent-core-2.1-7t64 libjq1 libonig5 libutempter0 tmux tree
0 upgraded, 7 newly installed, 0 to remove and 7 not upgraded.
mise apt: installed tmux, jq, tree
mise bootstrap: repos
Cloning into '/home/alice/src/dotfiles'...
done.
Cloning into '/home/alice/src/hello'...
done.
mise repos: applied ~/src/dotfiles, ~/src/hello
mise bootstrap: post-repos hooks
mise $ mise trust ~/src/dotfiles && mise -C ~/src/dotfiles dot apply --yes
mise trusted ~/src/dotfiles
mise files: copied ~/src/dotfiles/git/aliases to ~/.config/git/aliases
mise files: created symlink ~/.config/nvim -> ~/src/dotfiles/nvim
mise files: rendered ~/src/dotfiles/ssh/config.tmpl to ~/.ssh/config
mise files: applied ~/.config/git/aliases, ~/.config/nvim, ~/.ssh/config
mise edits: applied ~/.profile (line:editor), ~/.config/git/config (block:aliases)
mise bootstrap: dotfiles
mise files: all files are applied
mise bootstrap: shell activation
mise edits: applied ~/.bash_profile (block:activate)
mise bootstrap: tools
mise by @jdx – installing 1 tool
mise node@24.22.3 v24.22.3
mise node@24.22.3 11.19.1
mise ✓ node@24.22.3  3.9s  node-v24.22.3-linux-x64.tar.gz
mise ████████████████ 1/1 · installed 1 tool in 3.9s
mise bootstrap: running `bootstrap` task
[bootstrap] $ node --version
v24.22.3
```

(The explanation of syncing at the start, the `apt-get` download and unpacking lines, the installation progress, and the notices about `config.local.toml` are omitted.)

The following happened, from the top.

1. The two tracked files were restored. `config.toml` contains all the declarations you wrote on `laptop`.
2. As declared, three packages were installed.
3. Two repositories were cloned.
4. The `post-repos` hook trusted the cloned dotfiles repository and applied the deployments in it.
5. The shell config was written. The block for `~/.bashrc` was already in the restored file, so only `~/.bash_profile` was written.
6. Node.js was installed and the `bootstrap` task ran.

## Verifying

```console
$ mise bootstrap status
packages  apt:tmux        3.4-1ubuntu0.2              installed
packages  apt:jq          1.7.1-3ubuntu0.24.04.3      installed
packages  apt:tree        2.1.1-2ubuntu3.24.04.2      installed
repos     ~/src/dotfiles  main                        current
repos     ~/src/hello     main                        current
dotfiles  ~/.bashrc       track                       tracked
dotfiles  ~/.config/mise  track                       tracked
shell     bash_profile    bash ~/.bash_profile shims  applied
shell     bashrc          bash ~/.bashrc activate     applied
tools     node@24         24.22.3                     installed
```

It is the same as the `status` on `laptop`. `~/.bashrc` contains the aliases you added on `laptop` and `desktop`.

```console
$ cat ~/.bashrc
export EDITOR=vim
alias ll='ls -l'
alias gs='git status'
alias gd='git diff'
# >>> mise:activate >>> managed by mise — do not edit between markers
eval "$(mise activate bash)"
# <<< mise:activate <<<
```

Open a new shell, and both the tools and the packages work.

```console
$ node --version
v24.22.3
$ tmux -V
tmux 3.4
```

This machine is also connected to the setup repository. If you edit and save `~/.bashrc` here, the change reaches the other machines.

## What this recipe does not reproduce

The two commands restore only what you declared and what you tracked.

- Files that you did not track are not restored. Move SSH private keys and application data by some other means. Files whose names look like credentials are automatically excluded even when they are inside a tracked directory.
- Packages that you installed by running `apt install` directly are not in the declarations, so they are not installed. If you used `mise bootstrap packages use` on the old machine, they are recorded in the declarations.
- You need to complete authentication for private repositories before `mise bootstrap`.
- On a machine with a different OS, the `apt:` packages are skipped. Add a declaration for each OS, using the method in [`[bootstrap.packages]`: install OS packages](../bootstrap/packages.md).

If something goes wrong, fix the cause and run `mise bootstrap` again. The parts that are already done are skipped.
