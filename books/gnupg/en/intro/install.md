# Installing GnuPG

On most systems you can install GnuPG with a package manager. Once it is installed, first check it with `gpg --version`.

## Homebrew

```console
$ brew install gnupg
```

At the time of writing, Homebrew's `gnupg` was version 2.5.24. The formula also depends on `pinentry`, so that is installed together with it. If you want passphrase prompts in a desktop window, install `pinentry-mac` separately and point to it with `pinentry-program` in `gpg-agent.conf`. [`pinentry-program`: choose the passphrase prompt](../agent/pinentry.md) explains how to set it up.

## apt

On Debian and Ubuntu, install the `gnupg` package.

```console
$ sudo apt install gnupg
```

The version you get depends on the distribution release. Debian 13 installs 2.4.7.

## Building from source

If you need the latest version or a specific one, download a tarball from [the download page on gnupg.org](https://gnupg.org/download/) and build it. Install the dependencies first, in this order: libgpg-error, npth, libgcrypt, libassuan and libksba. Each one builds with the same steps: `./configure`, `make` and `make install`. GnuPG itself follows the same steps.

```console
$ tar xjf gnupg-2.5.24.tar.bz2
$ cd gnupg-2.5.24
$ ./configure --prefix=/usr/local
$ make
$ sudo make install
```

`build-aux/speedo.mk`, at the top of the source tree, downloads and builds the dependencies in one go. `make -f build-aux/speedo.mk native` builds everything under `PLAY/inst/` in the source tree.

## Checking the installation

```console
$ gpg --version | head -3
gpg (GnuPG) 2.5.24
libgcrypt 1.12.4
Copyright (C) 2026 g10 Code GmbH
```

`--version` also prints the algorithms that are available and the home directory where the configuration lives (the `Home:` line). The home directory defaults to `~/.gnupg`, and you can change it with the environment variable `GNUPGHOME`.
