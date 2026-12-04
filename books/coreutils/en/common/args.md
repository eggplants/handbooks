# `--` / `-` / `--help`: argument parsing

The options in `rm -rf` take effect the same way when you swap their order. Most people take this for granted, but it works because coreutils parses its arguments with `getopt_long`, an option-parsing function in the C library.

## Option forms and parsing order

An option has a short form such as `-r` and a long form such as `--recursive`. Short forms can be grouped, as in `-rf`. A long form can be abbreviated as long as what remains is still distinguishable from other options.

```console
$ rm --verb f
removed 'f'
$ rm --v nosuch
rm: option '--v' is ambiguous; possibilities: '--verbose' '--version'
Try 'rm --help' for more information.
```

`--verb` is interpreted as `--verbose` and works. `--v` could be either `--verbose` or `--version`, so it is an error.

GNU commands read options even when they come after file names.

```console
$ rm a.txt -v
removed 'a.txt'
```

**Setting the environment variable `POSIXLY_CORRECT` changes this behavior.** Every argument after the first file name is treated as a file name.

```console
$ POSIXLY_CORRECT=1 rm -v c.txt -f; ls
removed 'c.txt'
rm: cannot remove '-f': No such file or directory
b.txt
```

The command tries to delete a file named `-f` and fails. If you make a habit of putting options before file names when you write scripts, this difference will not cause trouble.

## `--`: end of options

A file name that starts with `-` is read as an option if you write it as is. After `--`, everything is treated as a file name. Putting `./` in front of the path gives the same result.

```console
$ cat -n
$ cat -- -n
y
$ cat ./-n
y
```

In the first example, `cat -n` reads `-n` as the option that numbers lines, and because there is no file, it waits for standard input. No input is supplied here, so nothing is printed.

## `-`: standard input

In many commands, an argument consisting of just `-` means standard input. With `cat`, you can mix files and standard input in one command line.

```console
$ echo hi | cat n.txt - n.txt
one
two
hi
one
two
```

## `--help` / `--version`: print usage and version

Most commands have `--help` and `--version`. `echo` and `test` also exist as builtins of `bash`. The builtin takes priority, so even if you type `echo --version` in the shell as usual, the `echo` executable does not run.

```console
$ type -a echo
echo is /usr/local/bin/echo
echo is /usr/bin/echo
echo is /bin/echo
```

Here the builtin has been disabled, so the paths of the executables are shown. To call the executable from `bash`, give the path, as in `/usr/bin/echo --version`, or write `env echo --version`.

## In uutils

Option parsing is done by a Rust library called `clap`, so errors look different. GNU prints a one-line message, while uutils prints a multi-line message that includes the usage. The quotation marks in messages also differ. In a UTF-8 locale, GNU encloses file names in `‘…’`, and uutils encloses them in `'…'`.

```console
$ rm --v nosuch
error: unexpected argument '--v' found

tip: a similar argument exists: '--version'

Usage: rm [OPTION]... FILE...

For more information, try '--help'.
$ sort --foo
error: unexpected argument '--foo' found

  tip: to pass '--foo' as a value, use '-- --foo'

Usage: sort [OPTION]... [FILE]...

For more information, try '--help'.
$ ls --color=bogus
error: invalid value 'bogus' for '--color[=<color>]'

  [possible values: always, auto, never]

For more information, try '--help'.
```

`POSIXLY_CORRECT` is ignored. `-f` is read as an option even though it comes later.

```console
$ POSIXLY_CORRECT=1 rm -v d.txt -f; ls
removed 'd.txt'
-n
a.txt
b.txt
n.txt
```

The output of `--help` and `--version` is worded differently from GNU's. If a script parses this output mechanically, watch out for the differences between implementations.
