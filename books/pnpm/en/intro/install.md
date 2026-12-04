# Installing `pnpm`

There are several ways to install pnpm, and all of them put the same single executable on your machine. If you already use a package manager, use that one; otherwise, use the official script.

## The official script

On Linux and macOS, the following script downloads and installs the latest pnpm. It does not need Node.js.

```console
$ curl -fsSL https://get.pnpm.io/install.sh | sh -
```

On Windows, run the following in PowerShell.

```powershell
Invoke-WebRequest https://get.pnpm.io/install.ps1 -UseBasicParsing | Invoke-Expression
```

The script has the downloaded pnpm run `pnpm setup`. `pnpm setup` places pnpm in `PNPM_HOME` (`~/.local/share/pnpm` on Linux, `~/Library/pnpm` on macOS) and appends lines like the following to the shell's configuration file, which is `~/.bashrc` for bash.

```sh
# pnpm
export PNPM_HOME='/home/alice/.local/share/pnpm'
case ":$PATH:" in
  ":$PNPM_HOME/bin:"*) ;;
  *) export PATH="$PNPM_HOME/bin:$PATH" ;;
esac
# pnpm end
```

Open a new terminal, or `source` the file that was modified, and `pnpm` is ready to use. If you do not want the script to change your shell configuration file, run it with `PNPM_NO_MODIFY_PATH=1`. It then only prints the lines you need to add and does not write to the file.

```console
$ curl -fsSL https://get.pnpm.io/install.sh | env PNPM_NO_MODIFY_PATH=1 sh -
```

To install a specific version, set `PNPM_VERSION` to that version when you run the script.

```console
$ curl -fsSL https://get.pnpm.io/install.sh | env PNPM_VERSION=12.23.0 sh -
```

## `npm`

If Node.js is installed, you can install pnpm with npm. Like the official script, `npx get-pnpm` puts the single executable in `PNPM_HOME` and sets up your PATH. If the project in the current directory specifies a pnpm version, it installs that version.

```console
$ npx get-pnpm
```

You can also install pnpm as a global npm package with `npm install -g`.

```console
$ npm install -g pnpm@latest
```

## Homebrew

```console
$ brew install pnpm
```

Update a pnpm that you installed with Homebrew through Homebrew (`brew upgrade pnpm`). `pnpm self-update` does not modify a pnpm that Homebrew installed.

## `mise`

```console
$ mise use -g pnpm
```

## Scoop

```console
$ scoop install pnpm
```

## From the releases page

The GitHub releases page (<https://github.com/pnpm/pnpm/releases>) has an archive for each OS and CPU; for Linux on x64 it is `pnpm-linux-x64.tar.gz`. You can run the extracted `pnpm` as it is, or run `pnpm setup` to put it in `PNPM_HOME`. The following example extracts the archive in `~/Downloads`.

```console
$ tar xzf pnpm-linux-x64.tar.gz
$ ./pnpm setup
Installing pnpm CLI globally from /home/alice/Downloads
.../global/v11/1ca1d-18ed79a08f88b800-0  | Progress: resolved 1, reused 0, downloaded 0, added 0
Packages are hard linked from the content-addressable store to the virtual store.
  Content-addressable store is at: /home/alice/.local/share/pnpm/store/v11
  Virtual store is at:             ../.local/share/pnpm/store/v11/links
.../global/v11/1ca1d-18ed79a08f88b800-0  | Progress: resolved 1, reused 0, downloaded 0, added 1, done

dependencies:
+ pnpm file:../../../../../../Downloads

Done in 26ms using pnpm v12.23.0
Appended new lines to /home/alice/.bashrc

The following configuration changes were made:
export PNPM_HOME='/home/alice/.local/share/pnpm'
case ":$PATH:" in
  ":$PNPM_HOME/bin:"*) ;;
  *) export PATH="$PNPM_HOME/bin:$PATH" ;;
esac

To start using pnpm, run:
source /home/alice/.bashrc
```

Besides `pnpm`, `pnpm setup` places the short aliases `pn`, `pnpx`, and `pnx` in `PNPM_HOME/bin`.

## Checking the installation

```console
$ pnpm --version
12.23.0
```

If an older pnpm installed by another method comes earlier on your PATH, it runs instead of the one you just installed. If `--version` does not print the version you expect, check which `pnpm` is running with `which pnpm` (`where.exe pnpm.*` on Windows).

## Updating `pnpm`

`pnpm self-update` updates pnpm to the version that the `latest` tag points to. If you pass a version, it switches to that version.

```console
$ pnpm self-update
$ pnpm self-update 12.25.1
```

When you run it inside a project that pins the pnpm version, `self-update` replaces the global pnpm and also rewrites the version written in the project's `package.json` ([`devEngines.packageManager`: pin the `pnpm` version](../versions/package-manager.md)).

## Shell completion

`pnpm completion <shell>` writes a completion script to standard output. The supported shells are `bash`, `zsh`, `fish`, and `pwsh`.

```console
$ pnpm completion zsh > ~/.pnpm-completion.zsh
$ echo 'source ~/.pnpm-completion.zsh' >> ~/.zshrc
```

Completion offers subcommands and options, and after `pnpm run` it also offers the script names from `package.json`. The short alias `pn` is completed as well.
