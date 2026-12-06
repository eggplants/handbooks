# `-c` / `-l` / `--files-without-match` / `-q`: print only counts and whether there is a match

Sometimes you do not need the contents of the matching lines, only a number, or which files contain a match. Only one of the options that change the form of the output takes effect in a single command.

| Option | Meaning |
|---|---|
| `-c`, `--count` | Print the number of matching lines for each file |
| `--count-matches` | Print the number of matched parts for each file |
| `-l`, `--files-with-matches` | Print the paths of files that have a matching line |
| `--files-without-match` | Print the paths of files that have no matching line |
| `-q`, `--quiet` | Print nothing and report only through the exit status |

## `-c` and `--count-matches`

`-c` prints the number of matching lines. A line with several matches counts as one. `--count-matches` prints the number of matched parts.

```console
$ rg -c TODO
README.md:1
bin/acme-deploy:1
src/acme/config.py:1
src/acme/server.py:1
web/app.js:1
$ rg -c e src/acme/utils.py
13
$ rg --count-matches e src/acme/utils.py
34
```

Combining `-o` and `-c` means the same as `--count-matches`. With `-v` and `--count-matches`, there is no such thing as a count of non-matching parts, so the combination is treated as `-c`.

Files with no matching line are not printed by default. With `--include-zero`, they are printed with 0.

```console
$ rg -c --include-zero TODO src
src/acme/__init__.py:0
src/acme/config.py:1
src/acme/server.py:1
src/acme/utils.py:0
src/acme/tasks.py:0
```

## `-l`: print only the names of files

```console
$ rg -l TODO
README.md
bin/acme-deploy
web/app.js
src/acme/config.py
src/acme/server.py
```

When you pass the output to `xargs`, combine it with `-0` so that paths containing spaces are handled safely ([Replace in bulk with `xargs` and `sed`](../recipes/replace-files.md)).

## `--files-without-match`: print the files with no match

You get the list of files that do not contain `TODO` with `--files-without-match`. Do not mistake it for the combination `-v -l` ([`-w` / `-x` / `-v`: change the match condition](../pattern/match-conditions.md)).

```console
$ rg --files-without-match TODO src
src/acme/__init__.py
src/acme/tasks.py
src/acme/utils.py
```

## `-q`: just find out whether there is a match

`-q` prints nothing and reports whether there is a match only through the exit status. You can use it in a shell `if` ([Exit status](../basics/exit-status.md)).
