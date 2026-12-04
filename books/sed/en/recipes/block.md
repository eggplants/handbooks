# Extract and replace the text between markers

You want to extract only the part of a Markdown file that is enclosed by `<!-- BEGIN -->` and `<!-- END -->`.

```console
$ cat notes.md
# Notes
intro line
<!-- BEGIN -->
first item
second item
<!-- END -->
outro line
$ sed -n '/BEGIN/,/END/p' notes.md
<!-- BEGIN -->
first item
second item
<!-- END -->
```

The marker lines are included. To leave them out, use the empty regular expression `//`. Inside a range, `//` stands for the regular expression evaluated last (the start or end marker of the range), so `!` can exclude just the marker lines.

```console
$ sed -n '/BEGIN/,/END/{//!p}' notes.md
first item
second item
```

## Replace a range with the contents of another file

Use `r` on the start line of the range and delete the whole range with `d`, and you can replace the contents.

```console
$ printf 'new 1\nnew 2\n' > new.txt
$ sed -e '/BEGIN/,/END/{' -e '/BEGIN/r new.txt' -e 'd' -e '}' notes.md
# Notes
intro line
new 1
new 2
outro line
```

The markers are gone too. `r` does not print the contents of the file at the point where the line itself is printed. It prints them at the end of the cycle, so a `d` in the same cycle does not remove them.

To keep the markers, jump to the end of the script with `b` on the marker lines, skipping `d`.

```console
$ sed -e '/BEGIN/r new.txt' -e '/BEGIN/,/END/{/BEGIN/b;/END/b;d' -e '}' notes.md
# Notes
intro line
<!-- BEGIN -->
new 1
new 2
<!-- END -->
outro line
```

**The empty regular expression `//` refers not to the regular expression written just before it, but to the one actually used last.** Rewrite the first example's `{//!p}` as `//!d` with an `r` command in between, and the `END` line is deleted. On the `END` line, `/BEGIN/r` was evaluated last, so `//` became `BEGIN`.

```console
$ sed -e '/BEGIN/,/END/{' -e '/BEGIN/r new.txt' -e '//!d' -e '}' notes.md
# Notes
intro line
<!-- BEGIN -->
new 1
new 2
outro line
```

## Keep only what is outside the range

```console
$ sed '/BEGIN/,/END/d' notes.md
# Notes
intro line
outro line
```
