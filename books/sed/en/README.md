# Introduction

You want to change `port=8080` to `port=9090` in a server's configuration file, and there is one such file for each of 30 servers. Opening them one by one in an editor is daunting, and it leaves no record of the change. Sometimes you want to cut out only the log lines from a particular time window. Neither job requires reading the content and making a judgment. Both come down to selecting lines by a fixed rule and rewriting them.

sed is a command that processes text line by line, built for getting jobs like these done in a single command line. It reads the input one line at a time, applies rules of the form "if the line looks like this, fix it like that", and prints the result. Instead of opening a file and moving a cursor around, you write the rules and run the text through them. You can also put sed in the middle of a pipeline to tidy up the output of other commands.

![Left: fixing one place at a time in an editor. Right: handing sed a rule and running everything through it.](images/before-after.svg)

You can learn the first step, substitution with the `s` command, in a few minutes. The rest falls into three parts: addresses, which choose lines; commands, which change them; and the hold space, which lets you work across multiple lines.

## Audience

This book assumes you have run commands in a shell and have used pipes and redirection. Knowing regular expressions helps, but Part 2 explains them from the basics.

## Version

The explanations and examples in this book are based on GNU sed 4.10, released on April 21, 2026. Check your version with `sed --version`. The sed that ships with macOS and BSD is a different implementation, and its options behave differently. The appendix summarizes the differences in [Differences from POSIX and BSD `sed`](appendix/portability.md).

## Conventions

Command lines start with `$` to set them apart from their output. The examples use the login name `alice` and the home directory `/home/alice`. They were run under the `C.UTF-8` locale. With a different locale, the language of error messages and the shape of the quotation marks can change.

```console
$ cat hello.txt
hello world
hello sed
goodbye world
$ sed 's/hello/HELLO/' hello.txt
HELLO world
HELLO sed
goodbye world
```

The files used in the examples (`hello.txt`, `fruits.txt`, `server.conf`, `access.log`, and others) are shown in full where they first appear. The example hosts use IP addresses from `192.0.2.0/24` and `203.0.113.0/24`, which are reserved for documentation.

## Reading this book

For everyday work, the chapter [Basic usage](basics/README.md) in Part 1 is all you need. Part 2 covers how scripts run, addresses, the `s` command, regular expressions, the other commands, the hold space, input and output, and writing scripts, in that order; you can go straight to whichever chapter you need. Part 3 collects worked examples, such as rewriting configuration files and tidying logs. The appendix lists the options and commands.
