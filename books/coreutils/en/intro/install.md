# Installing coreutils

Most Linux systems already have coreutils. You have a reason to install it again when you want a newer version, when you want the GNU commands on macOS, or when you want to try uutils.

First, check which implementation your commands come from.

```console
$ ls --version | head -1
ls (GNU coreutils) 9.12
$ type -a ls
ls is /usr/local/bin/ls
ls is /usr/bin/ls
ls is /bin/ls
```

The parentheses on the first line of `--version` show the implementation: `GNU coreutils` or `uutils coreutils`.

## Building from source

GNU tarballs are at <https://ftp.gnu.org/gnu/coreutils/>. The examples in this book were run with coreutils installed into `/usr/local` by the following steps.

```console
$ tar xf coreutils-9.12.tar.xz
$ cd coreutils-9.12
$ ./configure --prefix=/usr/local
$ make
$ sudo make install
```

## Installing with a package manager

| Environment | GNU | uutils |
|---|---|---|
| Debian, Ubuntu | Installed by default. On Ubuntu 26.04, the `gnu-coreutils` package | `apt install rust-coreutils` |
| Homebrew | `brew install coreutils` (9.12). Commands that macOS also has under the same name, plus `dir`, `dircolors`, and `vdir`, are installed with a `g` prefix (`gls`, `gsort`, and so on) | `brew install uutils-coreutils` (0.13.0) |
| Windows | Not covered | `winget install uutils.coreutils`, `scoop install uutils-coreutils` |
| Cargo | None | `cargo install coreutils --features unix --locked` |

The Homebrew formula also provides a `libexec/gnubin` directory. If you put it at the front of your `PATH`, as in `PATH="$HOMEBREW_PREFIX/opt/coreutils/libexec/gnubin:$PATH"`, you can use the commands without the prefix.

## Checking the installation

```console
$ ls --version | head -1
ls (GNU coreutils) 9.12
$ sort --version | head -1
sort (GNU coreutils) 9.12
```

When several implementations are installed, use `type -a` to see the order in which they are found in your `PATH`. If the shell's cache remembers an old location, run `hash -r`.
