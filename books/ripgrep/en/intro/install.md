# Installing `rg`

There are two ways to install `rg`: with a package manager, or by putting the official binary in place. Whichever you use, run `rg --version` afterward to check the version and whether PCRE2 is available.

## GitHub releases

The releases page <https://github.com/BurntSushi/ripgrep/releases> has an archive for each OS and CPU. On Linux x86_64, extract `ripgrep-16.0.0-x86_64-unknown-linux-musl.tar.gz`.

```console
$ cd ~
$ tar xzf ripgrep-16.0.0-x86_64-unknown-linux-musl.tar.gz
$ ls ripgrep-16.0.0-x86_64-unknown-linux-musl
COPYING	 LICENSE-MIT  README.md	 UNLICENSE  complete  doc  rg
$ ls ripgrep-16.0.0-x86_64-unknown-linux-musl/complete ripgrep-16.0.0-x86_64-unknown-linux-musl/doc
ripgrep-16.0.0-x86_64-unknown-linux-musl/complete:
_rg  _rg.ps1  rg-completions.nu	 rg.bash  rg.fish

ripgrep-16.0.0-x86_64-unknown-linux-musl/doc:
CHANGELOG.md  FAQ.md  GUIDE.md	rg.1
```

Besides the executable `rg`, the archive contains a man page (`doc/rg.1`) and completion scripts for each shell (`complete/`). Put `rg` in a directory on your `PATH` and it is ready to use.

```console
$ sudo install -m 755 ripgrep-16.0.0-x86_64-unknown-linux-musl/rg /usr/local/bin/rg
```

A `.deb` package for Debian-based Linux is also available (`ripgrep_16.0.0-1_amd64.deb`).

## Homebrew

```console
$ brew install ripgrep
```

The Homebrew formula is in `homebrew-core`, and the published version is 16.0.0. The formula depends on PCRE2.

## `mise`

```console
$ mise use -g ripgrep
```

`mise` fetches the release binary (the `gnu` build on Linux x86_64) and puts it on your `PATH`. You can pin the version by specifying it, as in `ripgrep@16.0.0`.

## Cargo

```console
$ cargo install ripgrep
```

This builds `ripgrep` from crates.io on your machine and installs it. It requires Rust 1.96 or later. If you want PCRE2, add `--features pcre2`. The executable you build contains debug information and looks large; run `strip` on it to make it smaller. `cargo binstall ripgrep` fetches the binary from GitHub as it is.

## `apt`

```console
$ sudo apt install ripgrep
```

It is in the official Debian and Ubuntu repositories. However, the version lags behind the ripgrep releases. On Ubuntu 26.04, `apt` installs 15.1.0, which cannot yet use the options that 16.0.0, the version this book covers, added (`-G` and `--in`). If an older version complains that an option is not recognized, check the version with `rg --version`.

## Other package managers

The table below collects the ones the official README lists. The package name is `ripgrep` in every case.

| Environment | Command |
|---|---|
| MacPorts | `sudo port install ripgrep` |
| Chocolatey | `choco install ripgrep` |
| Scoop | `scoop install ripgrep` |
| winget | `winget install BurntSushi.ripgrep.MSVC` |
| Arch Linux | `sudo pacman -S ripgrep` |
| Fedora | `sudo dnf install ripgrep` |
| openSUSE | `sudo zypper install ripgrep` |
| Gentoo | `sudo emerge sys-apps/ripgrep` |
| Nix | `nix-env --install ripgrep` |
| Void Linux | `sudo xbps-install -Syv ripgrep` |
| FreeBSD | `sudo pkg install ripgrep` |
| OpenBSD | `doas pkg_add ripgrep` |

## Checking the installation

`rg --version` prints the version and the features built into the binary.

```console
$ rg --version
ripgrep 16.0.0 (rev 669cb4c755)

features:+pcre2
simd(compile):+SSE2,-SSSE3,-AVX2
simd(runtime):+SSE2,+SSSE3,+AVX2

PCRE2 10.45 is available (JIT is available)
```

If the `features:` line has `+pcre2`, `-P` is available. With `-pcre2`, the binary was built without PCRE2, and `-P` causes an error ([`-P`: use lookahead and backreferences](../pattern/pcre2.md)). The `simd` lines show whether acceleration with SIMD instructions is available at build time and at run time.

How to install shell completions and the man page is explained in [`--generate`: generate completions and man pages](../shell/completion.md).
