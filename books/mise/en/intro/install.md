# Installing `mise`

There are two ways to install mise: with the official install script or with your OS's package manager. The official documentation recommends the install script on macOS and Linux, because it installs the executable from the official release as it is and lets you update with `mise self-update`.

Install mise by only one method on a machine. If two `mise` executables installed by different methods are both on `PATH`, the older one can keep being used.

## The install script

```console
$ curl -fsSL https://mise.run | sh
```

The script puts the executable at `~/.local/bin/mise`. If you do not specify a version, it selects the latest stable release that was published at least 24 hours ago. To install a particular version, pass `MISE_VERSION`.

```console
$ curl -fsSL https://mise.run | MISE_VERSION=v2026.11.14 sh
mise: installing mise...
######################################################################## 100.0%
mise: installed successfully to /home/alice/.local/bin/mise
mise: run `/home/alice/.local/bin/mise --help` to get started
$ ~/.local/bin/mise --version
2026.11.14 linux-x64 (2026-11-24)
```

If `~/.local/bin` is not on your `PATH`, call mise by its path, `~/.local/bin/mise`, until you integrate it with the shell. To change where it is installed, pass the path of the executable in `MISE_INSTALL_PATH`.

On Windows, run the following in PowerShell.

```console
> irm https://mise.run/powershell | iex
```

## Homebrew

```console
$ brew install mise
```

The Homebrew formula builds mise from source. The official documentation warns that this is slower than the official executable, and that releases also take longer to arrive. The formula installs shell completions along with mise.

## apt

On Debian 11 or later and Ubuntu 22.04 or later, you enable the mise repository with `extrepo` and install from it.

```console
$ sudo apt install -y extrepo
$ sudo extrepo enable mise
$ sudo apt update
$ sudo apt install -y mise
```

## Other methods

| Method | Command |
|---|---|
| dnf (Fedora 43 or later, RHEL 10 family) | `sudo dnf copr enable jdxcode/mise`, then `sudo dnf install mise` |
| pacman | `sudo pacman -S mise` |
| apk | `apk add mise` |
| MacPorts | `sudo port install mise` |
| winget | `winget install jdx.mise` |
| Scoop | `scoop install mise` |
| Cargo | `cargo install --locked mise` |

Update a mise installed by a package manager with that same package manager. Some, such as winget, take a few days to receive a new release.

## Verifying the installation

```console
$ mise --version
2026.11.14 linux-x64 (2026-11-24)
```

To inspect your whole setup, use `mise doctor`. Right after installation, it reports one problem: mise is not integrated with your shell. You will do that in [`mise activate`: integrate with your shell](../basics/activate.md), so you can leave it as it is for now.

## Shell completions

`mise completion <shell> --install` writes the completion script to the place where that shell looks for it.

```console
$ mise completion bash --install
installing to ~/.local/share/bash-completion/completions/mise
note: bash loads this on demand through bash-completion, which has to be installed and sourced by your shell for it to be read at all.
```

For bash, as the note in the output says, the bash-completion package must be installed and loaded by your shell. For zsh, mise prints a line to add to `fpath`, so write that line in `~/.zshrc`. If you installed mise from the Homebrew or apt package, completions for bash, zsh, and fish are already included.

## Updating and removing

Update a mise installed with the install script by running `mise self-update`. `mise upgrade` has a similar name, but it updates the tools you installed with mise, not mise itself.

To remove mise, first check what will be deleted with `mise implode --dry-run`.

```console
$ mise implode --dry-run
rm -rf /home/alice/.cache/mise
rm -rf /home/alice/.local/bin/mise
rm -rf /home/alice/.local/state/mise
```

`mise implode` deletes the executable, the installed tools, the cache, and the state. The example above was run with nothing installed, so the tool location (`~/.local/share/mise`) does not appear. The config directory (`~/.config/mise`) is kept unless you add `--config`. Remove the `mise activate` line that you wrote in your shell's config file yourself.
