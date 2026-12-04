# Introduction

`ls`, `cp`, `sort`, `date`. You type these commands almost every day, and all of them come from a single package, GNU Core Utilities (coreutils for short). Yet when a command's behavior puzzles you, the answer is spread across one manual page per command. The individual manuals make it hard to find out why `sort` orders lines differently from machine to machine, or why `rm` sometimes does not read `-f` as an option.

This book reorganizes the more than 100 commands in coreutils by what you want to do, and explains them with output from real runs. It first covers the conventions shared by all commands (how options are parsed, exit status, locale), then goes on to viewing contents, sorting, extracting, operating on files, inspecting, and connecting commands.

coreutils has a compatible implementation rewritten in Rust, uutils coreutils (uutils for short). Now that distributions such as Ubuntu ship it by default, you can no longer ignore which of the two your `ls` is. So this book adds an "In uutils" subsection to each section and compares the results of running the same command with both.

![The two implementations this book covers](images/two-implementations.svg)

## Audience

This book assumes you have typed commands in a shell and know what `cd`, `ls`, and `cat` do. Its main readers are developers who wonder, while writing a script, whether an option is portable, and operators of Linux servers. Shell script syntax is not covered.

## Version

The explanations and examples in this book are based on GNU coreutils 9.12, released on September 14, 2026, and uutils coreutils 0.13.0, released on November 20, 2026. Check your version with `ls --version`.

## Conventions

Command lines start with `$` and a space, and their output follows below. The examples use the user `alice`, the home directory `/home/alice`, and the working directory `/home/alice/work`.

```console
$ whoami
alice
$ pwd
/home/alice/work
```

The examples were run in an Ubuntu 26.04 container. GNU coreutils 9.12 was built from source and installed in the container, and uutils 0.13.0 is the release build for `x86_64-unknown-linux-gnu`. The environment variable `LANG` is `C.UTF-8`, `TZ` is `UTC`, and the working directory is a 64 MiB `tmpfs` (the numbers in the `df` examples follow from that size). Cases where the locale changes the result are covered separately in [Locale and collation order](common/locale.md).

The examples in the "In uutils" subsections were run in an environment where each command name is a symbolic link to the single `coreutils` executable. The command lines you type are the same as in the GNU examples. The exception is commands such as `echo` and `test`, which the shell has as builtins: in both the GNU and the uutils examples, they are set up to call the executable rather than the builtin.

## Reading this book

For everyday work, the [Basic usage](basics/README.md) chapter in Part 1 and the chapters [Viewing file contents](view/README.md), [Sorting and duplicates](order/README.md), and [Working with files](files/README.md) in Part 2 are enough. Look up the remaining chapters by command name when you need them. The [Command index](appendix/commands.md) at the end lists every command, with a link to the chapter that covers it.
