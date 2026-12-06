# `-U`: search across multiple lines

You want to find a function definition together with the docstring right after it. In a line-by-line search, the definition line and the docstring line are different lines, so no single pattern can find them. With `-U` (`--multiline`), you can write patterns that span newlines.

```console
$ rg -U 'def \w+\(.*\):\n\s+"""' src/acme/config.py
14:def get_timeout(config, name):
15:    """Return the timeout of a task, in seconds."""
```

The `\n` in the pattern corresponds to the newline at the end of the definition line. The lines that contain the matched range are all printed, with line numbers.

## `.` does not match a newline

Even with `-U`, `.` does not match a newline. If you connect `try:` to `except` with `.*`, there is a newline in between, so there is no match.

```console
$ rg -U 'try:.*except' src/acme/tasks.py; echo "exit=$?"
exit=1
```

To make `.` match newlines too, add `--multiline-dotall`. Writing `(?s)` in the pattern has the same effect.

```console
$ rg -U --multiline-dotall 'try:.*except' src/acme/tasks.py
15:    try:
16:        result = subprocess.run(
17:            config["tasks"][name]["cmd"], shell=True, timeout=timeout
18:        )
19:    except subprocess.TimeoutExpired:
$ rg -U '(?s)try:.*?except' src/acme/tasks.py
15:    try:
16:        result = subprocess.run(
17:            config["tasks"][name]["cmd"], shell=True, timeout=timeout
18:        )
19:    except subprocess.TimeoutExpired:
```

The `.*?` in the second pattern matches as little as possible, so it stops at the first `except`.

## Print only the matched part

Combined with `-o`, it prints only the matched range.

```console
$ rg -U -o 'def \w+\(.*\):\n\s+"""[^"]+' src/acme/config.py
14:def get_timeout(config, name):
15:    """Return the timeout of a task, in seconds.
```

## Cautions for large files

A multiline search cannot proceed by reading the file a little at a time. Because it is not known how many lines a match will span, `rg` has to load the whole file into memory. Using `-U` on a huge file uses a lot of memory. If `rg` can tell that the pattern cannot span multiple lines, it uses the fast line-by-line search even when you add `-U`.
