# Distribution packages

If `apt install asterisk` or `dnf install asterisk` is enough, you can skip the build. To see whether that hope holds, this section looks up the versions of the Debian, Ubuntu, and Fedora packages.

## Finding the distributed versions

```console
$ apt-cache policy asterisk
asterisk:
  Installed: (none)
  Candidate: (none)
  Version table:
$ apt-cache policy asterisk | head -n 6
asterisk:
  Installed: (none)
  Candidate: 1:20.6.0~dfsg+~cs6.13.40431414-2build5
  Version table:
     1:20.6.0~dfsg+~cs6.13.40431414-2build5 500
        500 http://archive.ubuntu.com/ubuntu noble/universe amd64 Packages
$ dnf -q list --available asterisk
Available packages
asterisk.i686   18.26.4-3.fc44 updates
asterisk.x86_64 18.26.4-3.fc44 updates
```

The results at the time of checking (December 7, 2026) are as follows.

| Distribution | `asterisk` package |
|---|---|
| Debian 13 (trixie) | None (`Candidate: (none)`) |
| Ubuntu 24.04 | 20.6.0 (`universe`) |
| Fedora 44 | 18.26.4 |

None of them is 24.0.0, the version this book covers. Debian 13 does not distribute a package of `asterisk` itself (it does distribute sound packages such as `asterisk-core-sounds-en`). The upstream project ended support for series 18 on October 20, 2025 (EOL). Series 20 has also been in its security-fixes-only period since October 19, 2026 (source: Asterisk Versions in the official documentation). The official documentation also says that there is no official repository that distributes packages and that the packages maintained by distributions can be old.

## Whether to use a package

For a test that connects only a few phones, an old version works. But a telephone PBX is an easy target for attacks from the internet, and whether you receive security fixes bears directly on how safely you can operate it. For a PBX in regular use, take a version that is within its support period, build it from source, and install it ([Building from source](build.md)).

If you use an Asterisk installed from a package, the configuration files are written the same way as in this book. The distributor, however, decides which modules were enabled in the build and where the files go. Check the version of your Asterisk with `asterisk -V` and the locations with `core show settings` or `asterisk.conf`.
