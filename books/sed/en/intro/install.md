# Installing `sed`

Most Linux systems already have it. The quickest way to find out is to run `sed --version`.

## Package managers

On Debian-based systems and Ubuntu, the `sed` package is installed by default. Alpine Linux comes with BusyBox's sed, so when you need the GNU version, install it with `apk add sed`.

On macOS, use `gnu-sed` from Homebrew.

```console
$ brew install gnu-sed
```

The Homebrew formula (which distributes 4.10) installs GNU sed under the name `gsed`, not `sed`. To call the GNU version as `sed`, add the `gnubin` directory to the start of your `PATH`, as the formula instructs.

```sh
# Put this in ~/.zshrc or ~/.bashrc
PATH="$HOMEBREW_PREFIX/opt/gnu-sed/libexec/gnubin:$PATH"
```

## Build from source

Download the tarball from the distribution site, <https://ftp.gnu.org/gnu/sed/>, and build it.

```console
$ curl -O https://ftp.gnu.org/gnu/sed/sed-4.10.tar.xz
$ tar xf sed-4.10.tar.xz
$ cd sed-4.10
$ ./configure --prefix="$HOME/.local"
$ make
$ make install
```

If you build from the Git repository, run `./bootstrap` first to generate `configure`, as `README-hacking` describes. For ordinary use, the tarball is easier.

## How to confirm the installation

```console
$ sed --version | head -1
sed (GNU sed) 4.10
```

If the first line begins with `sed (GNU sed)`, it is the GNU version. `make install` installs only the executable, the man page, and the info manual; it does not include shell completion scripts. `man sed` has a short description of usage, and `info sed` has the complete manual. `sed --help` also shows the list of options.
