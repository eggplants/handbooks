# Where to search: files, directories, and standard input

You pass the places to search as paths after the pattern. A path can be a file or a directory, and you can list several.

```console
$ rg TODO src bin/acme-deploy
bin/acme-deploy
7:# TODO: roll back on failure

src/acme/config.py
8:    # TODO: support the ACME_CONFIG environment variable

src/acme/server.py
28:    # TODO: shut down gracefully on SIGTERM
```

If you pass a directory, it walks below that directory recursively. If you pass a file, it searches only that file.

## When you omit the path

When you omit the path, `rg` decides where to search in the following order.

1. If standard input is connected to a pipe or a file, it searches standard input.
2. Otherwise (for example, when standard input is a terminal), it searches the current directory and below.

![How the search target is decided when the path is omitted: standard input if it is a pipe or a file, otherwise the current directory and below](../images/stdin-or-dir.svg)

To search the output of another command, just put `rg` at the end of the pipe.

```console
$ cat README.md | rg TODO
TODO: document the server mode.
```

Giving `-` as the path also searches standard input.

```console
$ echo hi | rg hi -
hi
```

**When standard input is connected to a pipe, `rg` without a path searches standard input, not the directory.** In a command in the middle of a pipeline, or in a script that is started with standard input connected to something, an `rg TODO` that you meant to run on a directory prints nothing. If the content that arrives on standard input has no `TODO`, the result is empty, and there is no error.

```console
$ echo hi | rg TODO; echo "exit=$?"
exit=1
```

If you mean to search the directory, give `.` explicitly.

```console
$ echo hi | rg TODO .
./README.md
15:TODO: document the server mode.

./bin/acme-deploy
7:# TODO: roll back on failure

./src/acme/config.py
8:    # TODO: support the ACME_CONFIG environment variable

./src/acme/server.py
28:    # TODO: shut down gracefully on SIGTERM

./web/app.js
11:// TODO: show the elapsed time of each task
```

When standard input is a terminal or is connected to `/dev/null`, `rg` without a path searches the current directory. With a redirect from a file, the contents of the file become standard input.

```console
$ rg TODO < README.md
TODO: document the server mode.
```

## Files you name are exempt from filtering

`.env` is listed in `.gitignore`, so it is not read when you search a directory.

```console
$ rg SECRET
$ rg SECRET .
```

But if you pass the file name directly, it is searched.

```console
$ rg SECRET .env
1:SECRET_KEY=not-a-real-secret
```

**A file whose name you pass directly is not excluded by `.gitignore` or the hidden-file rule.** The filtering rules apply only to files found while walking a directory. The contents of the hidden directory `.github` can also be searched if you pass the directory itself.

```console
$ rg checkout .github
.github/workflows/ci.yml
7:      - uses: actions/checkout@v4
$ rg checkout
```

The second command prints nothing, even though the same `checkout` is under `.github`.

## Displaying paths

The paths shown in the results keep the form of the paths you passed. If you pass `src`, you get `src/acme/...`; if you pass `./src`, you get `./src/acme/...`; if you pass `.`, you get `./...`. If you omit the path, the paths are shown relative to the current directory.
