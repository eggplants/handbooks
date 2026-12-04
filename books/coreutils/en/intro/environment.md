# Requirements

GNU coreutils, which you build and install, and uutils, whose binary you download, have very different prerequisites.

## GNU coreutils

Building requires a C compiler and `make`. The tarball includes `configure`, so you do not need autotools. For source obtained from Git, run `./bootstrap` to pull in gnulib, and prepare the build with autoconf, automake, and related tools.

The 9.12 `DEPENDENCIES` file lists the library prerequisites. The build succeeds without any of them, but some features are missing.

| Library | What happens when it is missing |
|---|---|
| systemd | On Linux systems that use systemd, `who`, `users`, and `pinky` cannot read login information |
| libselinux | `chcon` and `runcon` are not built, and file operations do not handle security contexts |
| libacl and libattr | `cp` and others do not carry over ACLs |
| GMP | `expr`, `basenc`, and `factor` cannot use optimized arbitrary-precision arithmetic (GMP is optional) |

The GNU version is written in C, so it needs no special runtime.

## uutils

The release comes with prebuilt binaries for the following environments (0.13.0).

| Platform | Targets |
|---|---|
| Linux | `x86_64`, `aarch64`, and `i686` in both glibc (`gnu`) and `musl` builds; `arm` in a glibc build only (`gnueabihf`); `riscv64gc` in a `musl` build only |
| Windows | MSVC builds for `x86_64`, `i686`, and `aarch64` |
| WebAssembly | `wasm32-wasip1`, `wasm32-wasip2` |

On macOS and FreeBSD, you install it through a package manager. The "Tier 1" platforms, where CI tests every command, are Linux, macOS, Windows, FreeBSD, OpenBSD, Android, and wasm32. Not every command works on every OS; for example, `chgrp` is not available on Windows.

The glibc binaries require a recent glibc. In an Ubuntu 24.04 container, the 0.13.0 glibc build failed to start with `libm.so.6: version 'GLIBC_2.43' not found`. On older distributions, use the `musl` build or build from source.
