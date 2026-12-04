# Requirements

First, check whether gawk is installed on your machine.

```console
$ command -v gawk >/dev/null && echo "gawk is installed" || echo "gawk is not installed"
gawk is installed
```

## Supported platforms

gawk runs on Unix-like operating systems such as Linux, macOS, BSD, and Solaris. It is configured with GNU Autoconf and Automake, so you can build it from source on any system that has a C compiler. The `README_d` directory of the distribution has notes for particular environments such as AIX, FreeBSD, macOS, Solaris, WSL, z/OS, and Alpine Linux.

For systems other than Unix, the distribution includes a `pc` directory for MS-Windows and a `vms` directory for OpenVMS.

## What you need, and what is nice to have

To build from source, you need a C compiler and `make`. You do not need Bison unless you modify the grammar file `awkgram.y`, because the distribution already contains `awkgram.c`, the file Bison generated.

The following features are enabled only when the libraries are present.

| Feature | Requirement |
|---|---|
| `-M` / `--bignum`: arbitrary-precision arithmetic | GMP and MPFR |
| `--debug`: line editing in the interactive debugger | GNU Readline |
| `@load`: dynamic extension libraries | An operating system that can load dynamic libraries (can be disabled with `--disable-extensions`) |

For all three, `configure` checks whether the requirement is available and enables the feature if it is.

## Environment for Japanese text

Functions such as `length()`, which counts characters, and `substr()` work in units of characters when the locale is UTF-8. With the locale set to `C`, they work in bytes.

```console
$ echo "あいう" | LC_ALL=C.UTF-8 gawk '{ print length($0) }'
3
$ echo "あいう" | LC_ALL=C gawk '{ print length($0) }'
9
```

In a shell where you handle text that contains Japanese, set a UTF-8 locale, such as `LANG=ja_JP.UTF-8` or `LANG=C.UTF-8`.
