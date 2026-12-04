# `=` / `l` / `F`: inspect line numbers and invisible characters

## `=`: print the line number

`=` prints the current line number on a line of its own.

```console
$ sed -n '/an/=' fruits.txt
2
```

`$=` counts the lines.

```console
$ sed -n '$=' fruits.txt
7
```

## `l`: print invisible characters in a visible form

`l` prints the pattern space with tabs and similar characters converted to symbols such as `\t`, and with `$` added at the end of the line. Use it to inspect invisible characters.

```console
$ printf 'tab\there\\ \001 é\n' | sed -n l
tab\there\\ \001 \303\251$
```

A tab appears as `\t` and a backslash as `\\`. Control characters and non-ASCII characters appear as octal byte values (`\001`, and `\303\251` for the UTF-8 of é). `$` is added at the end of the line. Long lines are wrapped, with a `\` at the end of each wrapped line.

```console
$ echo 'this is a rather long line of text to wrap somewhere' | sed -n 'l 20'
this is a rather lo\
ng line of text to \
wrap somewhere$
$ echo 'this is a rather long line of text to wrap somewhere' | sed -n -l 20 l
this is a rather lo\
ng line of text to \
wrap somewhere$
```

The wrap length is set by the number after `l` or by the `-l` option. If you specify nothing, it is 70, and specifying 0 turns wrapping off.

## `F`: print the file name

`F` prints the name of the input file currently being read. For standard input, it prints `-`.

```console
$ sed -n '1F' fruits.txt hello.txt
fruits.txt
$ sed -s -n '1F' fruits.txt hello.txt
fruits.txt
hello.txt
$ echo x | sed -n F
-
```

In the first example, line 1 of `hello.txt` does not appear because the two files are treated as one continuous input. To process each file separately, add `-s`.

## `z`: empty the pattern space

`z` empties the pattern space.

```console
$ echo foo | sed 'z'

$ echo foo | sed 'z;s/^/new/'
new
```

## `e`: run a command

`e` runs the pattern space as a shell command and replaces the pattern space with its output. Written in the form `e command`, it runs that command and prints its output before the current line.

```console
$ echo 'echo hi' | sed 'e'
hi
$ echo x | sed 'e echo before'
before
x
```

It runs an external command, so do not use it when the input cannot be trusted. You can forbid it with `--sandbox`.
