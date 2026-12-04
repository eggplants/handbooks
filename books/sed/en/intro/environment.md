# Operating environment

GNU sed runs on Linux and other Unix-like operating systems. Most Linux distributions include it from the start. macOS ships the BSD version of sed rather than the GNU version.

Building GNU sed 4.10 needs only a C compiler and `make`. No external libraries are required. Regular expressions use the `regex` module of gnulib, so you do not need to install a separate regular expression library either. In practice, unpacking the source and running `./configure && make` was enough to build it.

## The `sed` that ships with distributions

The version of sed that ships varies by distribution. The sed in Debian's stable release and in Ubuntu 24.04 was 4.9. The standard `sed` on Alpine Linux is BusyBox's implementation, and `sed --version` answers `This is not GNU sed version 4.0`. To use GNU sed there, install it with `apk add sed`.

Within the scope of this book, the differences between 4.9 and 4.10 hardly show up. The main differences are as follows.

- In the C locale, 4.10 error messages quote text with apostrophes, as in `'like this'`. 4.9 writes `` `like this' ``. Some messages also changed wording (for example, when the two strings of `y` have different lengths).
- Bug fixes went in, such as a fix for a race condition in `-i` combined with `--follow-symlinks`.
- 4.10 warns about non-portable backslash sequences in the `s` command when you use `--posix`.

To confirm that your sed is the GNU version, check the first line of `sed --version`.

```console
$ sed --version | head -1
sed (GNU sed) 4.10
```

## About the examples in this book

The examples were run with GNU sed 4.10 built from source. When the same examples were run again with Debian's 4.9 for comparison, the only differences were the quotation marks and wording of diagnostic messages and whether `--posix` printed a warning. Where behavior changed in 4.10, the text says so.
