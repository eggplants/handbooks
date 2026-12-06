# The output format differs between a terminal and a pipe

The same `rg TODO` prints in different forms when it writes to a terminal and when it writes to a pipe. In a terminal, it adds a heading for each file and line numbers, so that people can read the output easily. At the end of a pipe, it prints one `path:line content` per match, so that the following commands can process the lines easily.

```console
$ rg TODO
README.md
15:TODO: document the server mode.

web/app.js
11:// TODO: show the elapsed time of each task

bin/acme-deploy
7:# TODO: roll back on failure

src/acme/server.py
28:    # TODO: shut down gracefully on SIGTERM

src/acme/config.py
8:    # TODO: support the ACME_CONFIG environment variable
$ rg TODO | cat
README.md:TODO: document the server mode.
bin/acme-deploy:# TODO: roll back on failure
src/acme/config.py:    # TODO: support the ACME_CONFIG environment variable
src/acme/server.py:    # TODO: shut down gracefully on SIGTERM
web/app.js:// TODO: show the elapsed time of each task
```

The second output has no line numbers. Because the output went to `cat`, the destination is no longer a terminal.

| | Output to a terminal | Output to a pipe or a file |
|---|---|---|
| Heading for each file | Yes | No (`path:line` form) |
| Line numbers | Yes | No |
| Color | Yes | No |

![The same search results, in the form used for a terminal and in the form used for a pipe](../images/tty-vs-pipe.svg)

## Fixing the form

Each of the three differences can be fixed with its own option.

| Option | Effect |
|---|---|
| `--heading` / `--no-heading` | Add or omit the heading for each file |
| `-n` / `-N` | Add or omit line numbers |
| `--color=always` / `--color=never` | Add or omit color |

If you want line numbers at the end of a pipe too, add `-n`.

```console
$ rg -n TODO | cat
README.md:15:TODO: document the server mode.
bin/acme-deploy:7:# TODO: roll back on failure
src/acme/config.py:8:    # TODO: support the ACME_CONFIG environment variable
src/acme/server.py:28:    # TODO: shut down gracefully on SIGTERM
web/app.js:11:// TODO: show the elapsed time of each task
```

If you want the one-line form of `grep -rn` while printing to a terminal, add `--no-heading`.

```console
$ rg --no-heading TODO
README.md:15:TODO: document the server mode.
src/acme/config.py:8:    # TODO: support the ACME_CONFIG environment variable
src/acme/server.py:28:    # TODO: shut down gracefully on SIGTERM
bin/acme-deploy:7:# TODO: roll back on failure
web/app.js:11:// TODO: show the elapsed time of each task
```

`-p` (`--pretty`) turns on color, headings, and line numbers together. Use it when you pipe the output into a pager that can show color, such as `less -R`.

## When the file name is shown

Whether to show file names depends on the number of targets. When you search a directory, or pass two or more paths, the file names are shown. When you search just one file, or standard input, they are not.

```console
$ rg TODO README.md
15:TODO: document the server mode.
$ rg TODO README.md bin/acme-deploy
bin/acme-deploy
7:# TODO: roll back on failure

README.md
15:TODO: document the server mode.
```

`-H` (`--with-filename`) and `-I` (`--no-filename`) override this decision. `-H` prints the file name even when there is only one file.

```console
$ rg -H TODO README.md
README.md
15:TODO: document the server mode.
```

## Line numbers when you search only standard input

Even when the output goes to a terminal, no line numbers are added when only standard input is searched. This is because such a search often sits in the middle of a pipeline, and the following command then does not have to handle line numbers. Add `-n` if you need them.

```console
$ cat README.md | rg TODO
TODO: document the server mode.
$ cat README.md | rg -n TODO
15:TODO: document the server mode.
```
