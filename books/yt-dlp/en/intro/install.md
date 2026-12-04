# Installing `yt-dlp`

There are three main ways to install yt-dlp: put an official executable in place, install with pip, or install with your operating system's package manager. Your choice sets how you update and how soon a new release reaches you. yt-dlp has to keep up with changes to video sites, so an installation method that updates slowly leaves you putting up for a long time with bugs that have probably been fixed already.

## Official executables

Download the file for your operating system from the [release page](https://github.com/yt-dlp/yt-dlp/releases) and put it in a directory on your PATH.

| File | For |
|---|---|
| `yt-dlp.exe` | Windows (x64) |
| `yt-dlp_macos` | macOS |
| `yt-dlp_linux` | Linux (x86_64, glibc) |
| `yt-dlp` | Linux and BSD with Python installed |

On Linux and macOS, download it and make it executable like this.

```console
$ curl -L https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp -o ~/.local/bin/yt-dlp
$ chmod a+rx ~/.local/bin/yt-dlp
```

An official executable can update itself with `-U`. It also bundles the dependencies that are Python packages, and `yt-dlp-ejs`. It does not include ffmpeg or a JavaScript runtime, so install those separately ([Requirements](requirements.md)).

## pip

If you have a Python environment, you can install the PyPI package.

```console
$ python3 -m pip install -U "yt-dlp[default]"
```

Adding `[default]` installs the recommended dependencies, including `yt-dlp-ejs`. Without it, only yt-dlp itself is installed. Adding `curl-cffi` makes `--impersonate` available, and adding `deno` installs Deno through pip as well.

```console
$ python3 -m pip install -U "yt-dlp[default,curl-cffi,deno]"
```

To update, run the same command again.

## Homebrew

```console
$ brew install yt-dlp
```

Update with `brew upgrade yt-dlp`.

## Other package managers

yt-dlp is also packaged for the following package managers. Each package is maintained by someone other than the yt-dlp project, so it can take time before it reaches the latest version.

| Package manager | Command |
|---|---|
| pacman | `sudo pacman -Syu yt-dlp` |
| Snap | `sudo snap install --edge yt-dlp` |
| MacPorts | `sudo port install yt-dlp` |
| apk | `doas apk -U add yt-dlp` |
| Scoop | `scoop install yt-dlp` |
| Chocolatey | `choco install yt-dlp` |
| winget | `winget install --source winget --id yt-dlp.yt-dlp` |

Whether a package includes `yt-dlp-ejs` depends on the package. [Downloading from YouTube](../youtube/README.md) explains what to do when it does not.

## Check that it is installed

```console
$ yt-dlp --version
2026.11.23
```

The version is a date: the year, month, and day of the release.

## `-U` / `--update-to`: update

An official executable replaces itself with the latest version when you run it with `-U` (`--update`).

```console
$ yt-dlp -U
Latest version: stable@2026.11.23 from yt-dlp/yt-dlp
yt-dlp is up to date (stable@2026.11.23 from yt-dlp/yt-dlp)
```

A yt-dlp installed with pip or a package manager cannot replace itself. Even if a newer version exists, you get an error telling you to update with the method you used to install it.

```console
$ yt-dlp --update-to nightly
Current version: stable@2026.11.23 from yt-dlp/yt-dlp
Latest version: nightly@2026.12.02.233149 from yt-dlp/yt-dlp-nightly-builds
ERROR: You installed yt-dlp from a manual build or with a package manager; Use that to update
```

`stable` and `nightly` in this output are the names of release channels. There are three channels.

| Channel | Frequency | Character |
|---|---|---|
| `stable` | About once a month | The default. It contains changes that users of `nightly` and `master` have already tried |
| `nightly` | Every day that has changes | Work in progress. Recommended for regular users |
| `master` | Every push to the master branch | The latest fixes arrive at once, but bugs are more likely to get in too |

Despite what its name suggests, `stable` is the slowest of the three to follow changes to sites. It often happens that a video that fails on `stable` downloads on `nightly`. Before reporting a bug, you are also asked to try `nightly`.

`--update-to` lets you switch to a specific channel or version.

| Usage | Effect |
|---|---|
| `--update-to nightly` | Switches to the `nightly` channel and updates to its latest version |
| `--update-to stable@2026.11.23` | Switches to that tagged version in the `stable` channel |
| `--update-to 2026.11.23` | Switches to that tagged version in the current channel |

Once you switch, later runs of `-U` update within that channel. To install `nightly` with pip, add `--pre`.

```console
$ python3 -m pip install -U --pre "yt-dlp[default]"
```

**If you use a version more than 90 days old, yt-dlp prints a warning urging you to update on every run.** Writing `--no-update` in the configuration file or on the command line silences this warning.

## Shell completion

Completion files are provided for bash, zsh, and fish. The PyPI package installs them under the environment's `share/` directory (for bash, `share/bash-completion/completions/yt-dlp`). The official executables do not include them, so take the files under `completions/` from `yt-dlp.tar.gz` on the release page and put them in your shell's completion directory.
