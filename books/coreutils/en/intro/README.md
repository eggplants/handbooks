# What is coreutils?

When you type `cat`, the shell looks for an executable named `cat` somewhere on the system and starts it. You rarely stop to think that the executable behind it differs from shell to shell and from distribution to distribution.

GNU Core Utilities is a package from the GNU Project that gathers the basic commands for working with files, the shell, and text. It got this name on September 1, 2002, when three packages that had been separate were merged: fileutils (such as `ls`, `cp`, and `chmod`), textutils (such as `sort`, `cut`, and `tr`), and sh-utils (such as `date`, `test`, and `env`). The package's `README-package-renamed-to-coreutils` file records this history.

![Three packages become one, coreutils, which also uses gnulib; uutils is a separate reimplementation](../images/lineage.svg)

Development takes place on Savannah at <https://savannah.gnu.org/git/?group=coreutils>, with a mirror on GitHub at <https://github.com/coreutils/coreutils>. It is written in C and licensed under GPLv3 or later. The 9.12 `README` lists 109 programs that the package can build.

## Commands missing from the default build

Not all 109 programs are installed by `./configure && make install`.

```console
$ ls /usr/local/bin | grep -vx coreutils | wc -l
102
$ ls /usr/local/bin/arch /usr/local/bin/hostname /usr/local/bin/kill /usr/local/bin/uptime
ls: cannot access '/usr/local/bin/arch': No such file or directory
ls: cannot access '/usr/local/bin/hostname': No such file or directory
ls: cannot access '/usr/local/bin/kill': No such file or directory
ls: cannot access '/usr/local/bin/uptime': No such file or directory
```

Five of them, `arch`, `coreutils`, `hostname`, `kill`, and `uptime`, are neither built nor installed by default. The source file `build-aux/gen-lists-of-programs.sh` lists them as `disabled_by_default_progs`. To install them, pass an option such as `./configure --enable-install-program=arch,hostname,kill,uptime`. In addition, `chcon` and `runcon` are not installed in environments without SELinux support. Subtracting the seven that are not installed from 109 leaves 102, the number counted above. `grep -vx coreutils` leaves out `/usr/local/bin/coreutils`, which GNU did not install; in this book's environment it is the uutils executable (covered at the end of this chapter). The GNU examples in this book were run with this default build, too.

## gnulib: shared portability code

The coreutils source contains two directories, `lib/` and `gl/`, whose code comes from outside coreutils itself. gnulib (<https://github.com/coreutils/gnulib>) is a collection of portability code shared by GNU projects. It spares each project from writing its own versions of things that differ between operating systems, such as `printf`, `getopt`, and file tree traversal (`fts`).

The 9.12 `bootstrap.conf` lists 324 gnulib modules used by coreutils. In source obtained from Git, gnulib is included as a submodule in the `gnulib` directory; the release tarball contains the already expanded code in `lib/`.

```console
$ ls --version | head -3
ls (GNU coreutils) 9.12
Copyright (C) 2026 Free Software Foundation, Inc.
License GPLv3+: GNU GPL version 3 or later <https://gnu.org/licenses/gpl.html>.
```

## uutils, a separate implementation

uutils coreutils is a reimplementation of coreutils in Rust, developed at <https://github.com/uutils/coreutils>. It is licensed under MIT, and it is built on the policy of treating any difference from the GNU version as a bug. Its first goal is to match GNU's output and exit status, and it also aims to make the same commands available on Linux, macOS, Windows, FreeBSD, and other platforms.

Version 0.13.0 is built as a single executable named `coreutils` (a multi-call binary). You choose the command with the first argument, or by the name of a symbolic link to the executable.

```console
$ coreutils --version
coreutils 0.13.0 (multi-call binary)
$ coreutils ls --version
ls (uutils coreutils) 0.13.0
$ coreutils --list | wc -l
107
```

According to the README, uutils is installed by default from Ubuntu 25.10. Checking what the Ubuntu 26.04 image contains shows that a package named `coreutils-from-uutils` provides links such as `/usr/bin/ls`, while the GNU version is installed separately as `gnu-coreutils`.

```console
$ dpkg -l coreutils-from-uutils gnu-coreutils rust-coreutils | tail -3 | awk '{print $2, $3}'
coreutils-from-uutils 0.0.0~ubuntu25
gnu-coreutils 9.7-3ubuntu2.1
rust-coreutils 0.10.0-1ubuntu2~26.04.1
$ ls --version | head -1
ls (GNU coreutils) 9.12
```

Here, `ls` is GNU 9.12 (the one built from source for this book). On a stock Ubuntu 26.04, the same command identifies itself as uutils 0.10.0.
