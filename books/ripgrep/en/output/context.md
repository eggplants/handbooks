# `-A` / `-B` / `-C`: show the lines before and after

The matching line alone sometimes does not show the flow around it. If you pass a number of lines to `-C` (`--context`), `rg` also prints the lines before and after each match.

```console
$ rg -C 1 'timeout = ' acme.toml
6-cmd = "make build"
7:timeout = 120
8-
--
10-cmd = "pytest -q"
11:timeout = 60
12-
--
14-cmd = "bin/acme-deploy production"
15:timeout = 300
```

A matching line starts with `line number:`, and a context line starts with `line number-`. You can tell them apart by whether the separator is `:` or `-`. A `--` line goes between matches that are far apart.

| Option | Meaning |
|---|---|
| `-A N`, `--after-context` | Print the N lines after the matching line |
| `-B N`, `--before-context` | Print the N lines before the matching line |
| `-C N`, `--context` | Print the N lines before and after |

![A matching line and the lines around it. A matching line has ":" after the line number, and the surrounding lines have "-"](../images/context.svg)

```console
$ rg -A 2 'def retry' src/acme/utils.py
11:def retry(func, attempts=3, delay=1.0):
12-    for attempt in range(1, attempts + 1):
13-        try:
$ rg -B 2 -n 'raise TaskError' src/acme/tasks.py
18-        )
19-    except subprocess.TimeoutExpired:
20:        raise TaskError(f"task {name} timed out after {timeout}s")
```

Two matches whose surrounding lines overlap are printed as one group.

## Changing the separator

You can change the separator between groups of matches with `--context-separator`.

```console
$ rg --context-separator '~~' -A 1 'timeout = ' acme.toml
7:timeout = 120
8-
~~
11:timeout = 60
12-
~~
15:timeout = 300
```

The symbols between the line number and the text (`:` and `-`) can be changed with `--field-match-separator` and `--field-context-separator`.

```console
$ rg --field-match-separator '|' -n TODO README.md
15|TODO: document the server mode.
```

## Telling context lines apart by color

In a terminal, you can also make the surrounding lines look different so that the matching line stands out (`highlight` in [`--color` / `--colors`: set colors](color.md)).
