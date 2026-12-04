# `[bootstrap.packages]`: install OS packages

Some commands, such as `tmux` and `jq`, are used in every project and need only one copy per machine. The natural way to install them is with the OS package manager. `[bootstrap.packages]` declares which packages you want to have installed. The installation itself is done by mise calling the package manager.

## Declaring packages

Add this to the global config.

```toml
[bootstrap.packages]
"apt:tmux" = "latest"
"apt:jq" = "latest"
```

The key is `package-manager:package-name`, and the value is the version. `"latest"` means "it is enough that it is installed", and any installed version satisfies it.

## Checking the state and applying

```console
$ mise bootstrap packages status
apt  tmux     missing
apt  jq       missing
```

`mise bootstrap packages apply --dry-run` shows the commands that mise would run, exactly as they are.

```console
$ mise bootstrap packages apply --dry-run
sudo env DEBIAN_FRONTEND=noninteractive apt-get update
sudo env DEBIAN_FRONTEND=noninteractive apt-get install -y -- tmux jq
```

mise does not handle packages itself. It builds an `apt-get` command and runs it with `sudo`. You can read what will be executed before it is.

You can apply with `mise bootstrap packages apply` or with the whole `mise bootstrap`. Here, run only the packages part with `--only`.

```console
$ mise bootstrap --only packages
mise bootstrap: system packages
mise $ sudo env DEBIAN_FRONTEND=noninteractive apt-get update
Reading package lists...
mise $ sudo env DEBIAN_FRONTEND=noninteractive apt-get install -y -- tmux jq
Reading package lists...
Building dependency tree...
Reading state information...
The following additional packages will be installed:
  libevent-core-2.1-7t64 libjq1 libonig5 libutempter0
The following NEW packages will be installed:
  jq libevent-core-2.1-7t64 libjq1 libonig5 libutempter0 tmux
0 upgraded, 6 newly installed, 0 to remove and 7 not upgraded.
mise apt: installed tmux, jq
```

(The download and unpacking lines from `apt-get` and the notice about `config.local.toml` are omitted.)

```console
$ mise bootstrap packages status
apt  tmux  3.4-1ubuntu0.2          installed
apt  jq    1.7.1-3ubuntu0.24.04.3  installed
$ tmux -V
tmux 3.4
```

**`"latest"` does not mean "keep up to date".** `apply` only installs packages that are missing and does not update ones that are installed. To update them, run `mise bootstrap packages upgrade`.

## Adding a package with a command

`mise bootstrap packages use` is the package version of `mise use`. It adds to the config and installs.

```console
$ mise bootstrap packages use apt:tree
mise ~/.config/mise/config.toml: added apt:tree
mise $ sudo env DEBIAN_FRONTEND=noninteractive apt-get install -y -- tree
Reading package lists...
Building dependency tree...
Reading state information...
The following NEW packages will be installed:
  tree
0 upgraded, 1 newly installed, 0 to remove and 7 not upgraded.
mise apt: installed tree
$ grep -A4 "bootstrap.packages" ~/.config/mise/config.toml
[bootstrap.packages]
"apt:tmux" = "latest"
"apt:jq" = "latest"
"apt:tree" = "latest"
```

(Here too, the intermediate lines from `apt-get` and the notice about `config.local.toml` are omitted.)

If you run `apt install` directly, the package is not recorded in the declarations and will not be installed on the next machine. With `mise bootstrap packages use`, installing it locally and recording it in the declarations happen together.

## Using the same config across several OSes

When you share config across several machines, you run into the problem that the package manager differs by OS. There are two ways to write it.

One is to list a declaration for each package manager. Declarations for a package manager that the machine does not have are skipped. You can also add `os` to specify the target OS explicitly.

```toml
[bootstrap.packages]
"apt:tmux" = "latest"
"brew:tmux" = { os = "macos" }
```

The other is to leave out the package manager. mise picks one that works on that machine: apt on Ubuntu, dnf on Fedora, and Homebrew on macOS. When the package name differs between package managers, write the mapping in `names`.

```toml
[bootstrap.packages]
git = "latest"
openssl = { names = { apt = "libssl-dev", dnf = "openssl-devel" } }
```

The supported package managers are apt, dnf, pacman, zypper, apk, AUR, Flatpak, Snap, and Nix on Linux; Homebrew on macOS and Linux; Homebrew Cask, MacPorts, and the Mac App Store (`mas`) on macOS; and WinGet, Scoop, and Chocolatey on Windows.

## `mise bootstrap plan`: get a list of changes

`mise bootstrap plan` lists what would be created and what would change for declarations whose state can be compared, such as packages and repositories.

```console
$ mise bootstrap plan
create  package:apt:tmux     missing  installed (any version)
create  package:apt:jq       missing  installed (any version)
Plan: 2 create, 0 update, 0 unchanged, 0 remove, 0 run, 0 unknown
```

This is the output from running it before the packages were installed. After installing them, everything becomes `unchanged`.

```console
$ mise bootstrap plan --detailed-exitcode; echo "exit=$?"
unchanged  package:apt:tmux     installed (3.4-1ubuntu0.2)          installed (any version)
unchanged  package:apt:jq       installed (1.7.1-3ubuntu0.24.04.3)  installed (any version)
unchanged  package:apt:tree     installed (2.1.1-2ubuntu3.24.04.2)  installed (any version)
Plan: 0 create, 0 update, 3 unchanged, 0 remove, 0 run, 0 unknown
exit=0
```

With `--detailed-exitcode`, the command exits with 0 if there are no changes, 2 if there are changes, and 1 if planning fails. Combined with `--json`, you can use it to check the state from scripts.

`plan` covers packages, repositories, system files, services, and so on. It does not include dotfiles, shell config, tools, or the `bootstrap` task. To see everything including those, use `mise bootstrap --dry-run`.
