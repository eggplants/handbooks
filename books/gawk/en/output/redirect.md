# Redirection and pipes: close them with `close()`

You want to split a log into successes and failures and save them in separate files. If you add `>` to `print`, you can choose the destination in the same way as in the shell.

## Writing to a file: `>` and `>>`

```console
$ gawk '$9 == 200 { print $7 > "ok.txt" } $9 != 200 { print $7 > "ng.txt" }' access.log
$ cat ng.txt
/missing.html
/api/login
/about.html
```

**`>` empties the file only when it first opens it.** Unlike the shell, it does not overwrite the file on every `print`. No matter how many times the same program runs `print >` to the same file, the output keeps being appended. To add to the end of a file that already has content, use `>>`.

```console
$ gawk 'BEGIN { print "a" > "t.txt"; print "b" > "t.txt"; close("t.txt"); print "c" >> "t.txt"; close("t.txt"); while ((getline l < "t.txt") > 0) print "read:", l }'
read: a
read: b
read: c
```

To read back a file you wrote, within the same program, close it with `close()` before reading. Before the file is closed, what you wrote may not have reached it yet.

## Piping to a command: `|`

`print | "command"` passes the output to the standard input of the command. Lines printed to the same command string all go to a single command.

```console
$ gawk '{ print $1 | "sort -u" }' access.log
192.0.2.10
192.0.2.11
192.0.2.12
198.51.100.7
```

## `close()`: wait for the command to finish

A command finishes when gawk exits or when you call `close()`. When standard output is connected to a pipe or a file, what you `print` collects in a buffer and comes out all at once when gawk exits. As a result, the output of the command and your own output may not appear in the order you expect.

```console
$ gawk '{ print $1 | "sort -u" } END { print "== unique ips ==" }' access.log
192.0.2.10
192.0.2.11
192.0.2.12
198.51.100.7
== unique ips ==
```

The heading came out after the output of `sort`. If you call `close()`, the command ends right there and its output is flushed completely.

```console
$ gawk '{ print $1 | "sort -u" } END { close("sort -u"); print "== total ==", NR }' access.log
192.0.2.10
192.0.2.11
192.0.2.12
198.51.100.7
== total == 8
```

To print the heading first, print it in `BEGIN`.

```console
$ gawk 'BEGIN { print "== unique ips ==" } { print $1 | "sort -u" }' access.log
== unique ips ==
192.0.2.10
192.0.2.11
192.0.2.12
198.51.100.7
```

`close()` returns 0 when it closes successfully. If you pass a name that was not open, it returns -1.

```console
$ gawk 'BEGIN { print close("never-opened") }'
-1
```

## Writing to standard error

`/dev/stderr` and `/dev/stdout` are file names that gawk handles specially. Write error messages to standard error.

```console
$ gawk 'BEGIN { print "to stderr" > "/dev/stderr"; print "to stdout" }' 2>/dev/null
to stdout
```

If gawk cannot write to a file, it stops with a fatal error.

```console
$ gawk 'BEGIN { print "a" > "/nonexistent/dir/x" }'; echo "exit status: $?"
gawk: cmd. line:1: fatal: cannot redirect to `/nonexistent/dir/x': No such file or directory
exit status: 2
```

## `exit`: set the exit status

`exit number` sets the exit status of gawk. Even if you run `exit` inside `BEGIN`, the action of `END` still runs.

```console
$ gawk 'BEGIN { exit 3 } END { print "the END action runs" }'; echo "exit status: $?"
the END action runs
exit status: 3
```
