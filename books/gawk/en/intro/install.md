# Installing `gawk`

Some Linux distributions ship with gawk installed, and others do not. Installing it with a package manager is the easiest way. Build from source when you need a particular version.

## Package managers

| Environment | Command |
|---|---|
| Debian, Ubuntu | `sudo apt install gawk` |
| macOS (Homebrew) | `brew install gawk` |

The package version follows the distribution's update policy and is not necessarily the latest. On the Ubuntu system where this book was written, `apt` chose gawk 5.3.2. The Homebrew formula is named `gawk`, and its version at the time of writing was 5.4.2.

`--csv` is available in 5.3.0 and later, and `@nsinclude` and the new default regular expression engine in 5.4.0 and later. If the packaged gawk is old, check its version with `gawk --version`.

## Building from source

The distribution files are at <https://ftp.gnu.org/gnu/gawk/>, where `gawk-5.4.2.tar.gz` and `gawk-5.4.2.tar.xz` are available. Extract the archive and build it with `configure` and `make`.

```console
$ tar xf gawk-5.4.2.tar.xz
$ cd gawk-5.4.2
$ ./configure --prefix="$HOME/.local"
$ make
$ make check
$ make install
```

`--prefix` sets the installation directory. `make check` runs the bundled test suite. If the following libraries are present, `configure` finds them and enables the features that use them.

- GMP and MPFR: the arbitrary-precision arithmetic used by `-M` / `--bignum`
- GNU Readline: line editing in the `--debug` debugger

## Checking the installation

`gawk --version` shows the version and whether MPFR is available, among other things.

```console
$ gawk --version | head -1
GNU Awk 5.4.2, API 4.1, PMA Avon 8-g1, (GNU MPFR 4.2.2, GNU MP 6.3.0)
$ gawk 'BEGIN { print "hello, gawk" }'
hello, gawk
```

A `BEGIN` program runs once, before any input is read. This example finishes even though no input file is given.

## Manuals

You can read the manual of a packaged gawk with `man gawk`. The complete documentation is in Info format, available with `info gawk`, and on the web at <https://www.gnu.org/software/gawk/manual/gawk.html>.
