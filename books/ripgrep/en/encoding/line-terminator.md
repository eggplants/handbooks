# `--crlf` / `--null-data`: change the line terminator

`rg` reads a newline (LF) as the line terminator. For data whose terminator is a different character, `^` and `$` do not match where you expect.

## `--crlf`: Windows newlines

A file created on Windows ends each line with CR LF (`\r\n`). `$` matches just before the LF, so the CR remains and `$` does not match at the end of the line.

```console
$ rg 'line$' legacy/crlf.txt; echo "exit=$?"
exit=1
```

All three lines end with `line`, but they did not match. With `--crlf`, `rg` treats CR LF as the line terminator, and `$` matches just before the CR.

```console
$ rg --crlf 'line$' legacy/crlf.txt
1:first line
2:second line
3:third line
```

Even without `--crlf`, writing `line\r$` matches.

## `--null-data`: NUL-separated data

`--null-data` makes the line terminator a NUL byte instead of a newline. Use it when you search NUL-separated output such as that of `find -print0` and `git ls-files -z`.

```console
$ git ls-files -z | rg --null-data tasks | tr '\0' '\n'
src/acme/tasks.py
tests/test_tasks.py
```

The output is also separated by NULs, so here it was converted to newlines with `tr` for display. Data that contains NUL bytes is searched, rather than excluded as binary, as long as `--null-data` is given.
