# Operating environment

ripgrep runs on Linux, macOS, and Windows. The GitHub releases page offers binaries for the following combinations.

| OS | CPU |
|---|---|
| Linux | x86_64, i686, aarch64, armv7, riscv64, s390x |
| macOS | x86_64, aarch64 (Apple silicon) |
| Windows | x86_64, i686, aarch64 |

For Linux there are a `gnu` build that depends on glibc and a statically linked `musl` build (both exist for x86_64 and aarch64). The musl build runs regardless of the glibc version on your machine. The examples in this book were run on the x86_64 musl build.

FreeBSD, OpenBSD, NetBSD, and Haiku get ripgrep as a package of the OS itself. On an environment that is not in the table above, you build from source.

## External commands

Ordinary searches need no external commands. You need them only when you use the following two features.

- Searching compressed files with `-z`: depending on the file format, `rg` looks for one of `gzip`, `bzip2`, `xz`, `lz4`, `brotli`, `zstd`, or `uncompress` in `PATH` and calls it. `rg` has no decompression code of its own, so it leaves the work to these external commands.
- Converting files before the search with `--pre`: `rg` runs the command you specify.

Details are in [`-z`: search compressed files](../preprocess/search-zip.md) and [`--pre` / `--pre-glob`: preprocess files with any command](../preprocess/pre.md).

## Building from source

Building requires Rust compiler 1.96 or later. The repository's `Cargo.toml` says `rust-version = "1.96"`. To include PCRE2, enable the `pcre2` feature, as in `cargo build --release --features pcre2`. If the system has the PCRE2 library, `rg` links against it. If not, it builds PCRE2 from source with a C compiler and links it statically.
