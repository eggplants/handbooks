# Input, output, and options

sed's input is either the files named on the command line or, if you omit them, standard input. The file name `-` refers to standard input. The output goes to standard output, so to keep the result, redirect it or write it back with `-i`.

```console
$ echo 'from stdin' | sed 's/from/via/' - hello.txt
via stdin
hello world
hello sed
goodbye world
```

Several options change how input and output are handled.

| Option | Effect | Explained in |
|---|---|---|
| `-n` | Turn off autoprint | [How scripts run: the pattern space and the cycle](../cycle/README.md) |
| `-i` | Rewrite files | [`-i`: edit files in place](../basics/in-place.md) |
| `-s` | Treat files separately | [`-s`: process each file separately](separate.md) |
| `-z` | Use NUL as the line separator | [`-z`: process NUL-separated data](null-data.md) |
| `-u` | Reduce input and output buffering | [`-u`: stream output without waiting](unbuffered.md) |
| `--posix`, `--sandbox` | Forbid extensions and external operations | [`--posix` / `--sandbox`: restrict behavior](modes.md) |
| `-l N` | Set the wrap length of `l` | [`=` / `l` / `F`: inspect line numbers and invisible characters](../commands/inspect.md) |

## Files without a trailing newline

If the last line of the input has no newline, the output keeps it without a newline too. sed carries over the state of the end of the input as it is.

```console
$ printf 'x' | sed 's/x/y/' | od -c | head -1
0000000   y
$ printf 'a\nb' | sed p | od -c | head -1
0000000   a  \n   a  \n   b  \n   b
```

In the second example, the last `b` is printed twice, but only the first `b` gets a newline after it. For scripts that add or reorder lines, you should check in the output that the presence or absence of a newline at the end of the file has not changed unintentionally.
