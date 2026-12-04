# Passing a program to `gawk`

A job that started as a one-liner grows longer with every condition you add. Packing many lines into single quotes makes the program hard to fix and hard to read. So it is worth knowing how to pass a program to gawk, and choosing the way that fits the situation.

You can pass three kinds of things to gawk: the program, the variables and settings for the program, and the files to read.

```text
gawk [options] 'program' [var=value | file] ...
gawk [options] -f program-file [var=value | file] ...
```

There are two ways to pass the program: write it directly on the command line, or put it in a file and pass it with `-f`. A `var=value` written where a file would go is assigned when gawk reaches that position. If you pass no files at all, gawk reads standard input. A `-` as a file name also means standard input.

```console
$ printf 'a b\n' | gawk '{ print $1 }' -
a
```
