# System requirements

Before installing Asterisk, you want to know whether it will run in your environment. On Linux it probably will, and x86 Linux is what the project itself checks.

## OS and CPU

According to the official documentation, the project tests and supports 32-bit and 64-bit x86 platforms running releases of CentOS, RHEL, Fedora, Ubuntu, and Debian that have not reached the end of their support. Support for other Linux distributions and operating systems is done by the community on a best-effort basis (source: Supported Platforms in the official documentation). The `README.md` in the source says there are reports that Asterisk also runs on macOS and the BSDs.

All the examples in this book were run on x86_64 Debian 13 (trixie), inside Docker containers.

## Compiler

Building Asterisk requires GCC, because Asterisk 1.8 and later depend on GCC extensions (used to implement the `RAII_VAR` macro). Some modules are written in C++, so install `g++` as well. The official documentation says only that Clang support is in progress, and it was not verified for this book.

## Libraries

`./configure` fails if it cannot find the following libraries.

| Required library | Purpose |
|---|---|
| `libedit` | Line editing in the CLI |
| `libuuid` | Generating identifiers |
| `libsqlite3` | Storage for the built-in database (AstDB) |
| `libjansson` 2.11 or later | JSON processing. With `./configure --with-jansson-bundled`, the bundled copy is used |

PJSIP, the SIP implementation bundled with Asterisk, is downloaded and built from source by default (`--with-pjproject-bundled` is the default). The download and build need `wget`, `bzip2`, and `patch`. As for the libraries of the other features (`libssl`, `libcurl`, `libsrtp2`, `unixODBC`, `libspeex`, `libogg`, `libvorbis`, and others), a missing library means that the modules of that feature are not built. If you plan to use TLS, SRTP, or ODBC, you need to install the libraries first.

The script `contrib/scripts/install_prereq` installs the required packages in one go. [Building from source](../install/build.md) runs it.

## Phones and hardware

If you use only IP phones (SIP), you need no special hardware. Connecting analog phones or legacy lines such as ISDN directly takes a supported card. `README.md` lists as supported hardware all of Sangoma's analog and digital interface cards, full-duplex sound cards supported by PortAudio, and the Xorcom Astribank channel bank. This book covers only SIP and does not go into configuring cards.

## The environment used

The examples in this book were run with the Asterisk containers (`pbx`, and `itsp` in the role of the outside line provider) and the phone containers (`alice`, `bob`, and `carol`, running the SIP client baresip) on the Docker bridge network `192.168.50.0/24`. The address of `pbx` is `192.168.50.10`. What a phone does is written in prose, as in "alice calls 600".
