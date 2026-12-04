# Common conventions

Before you learn the commands one by one, it helps to know the conventions that every coreutils command follows, because you will get stuck less often. The conventions cover how options are told apart from arguments, how success and failure are reported, which locale governs characters and numbers, which unit sizes are printed in, and how symbolic links are handled. This chapter takes these five in turn.

Most commands print their usage to standard output with `--help` and their version with `--version`, and then exit with status 0. There are two exceptions. `false` exits with status 1 even after printing its usage. `test` reads `--help` as a string to test, so it prints nothing.

```console
$ sort --help | head -n 4
Usage: sort [OPTION]... [FILE]...
  or:  sort [OPTION]... --files0-from=F
Write sorted concatenation of all FILE(s) to standard output.
$ sort --version | head -n 1
sort (GNU coreutils) 9.12
$ false --help >/dev/null; echo $?
1
$ test --help | wc -l
0
$ [ --help | head -n 1
Usage: test EXPRESSION
```

`[` is another name for `test`, but `[ --help`, without a closing bracket, is the one form that prints usage.

## In uutils

The wording of `--help` differs from GNU's. `--version` prints just the implementation name and the version on one line.

```console
$ sort --help | head -n 4
Display sorted concatenation of all FILE(s). With no FILE, or when FILE is -, read standard input.

Usage: sort [OPTION]... [FILE]...
$ sort --version
sort (uutils coreutils) 0.13.0
```
