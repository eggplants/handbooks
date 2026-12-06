# `-w` / `-x` / `-v`: change the match condition

If the pattern matches anywhere in a line, that line is a result. You can change this condition in three ways: limit it to words, limit it to whole lines, or invert it.

## `-w`: match as a word

If you search for `task`, it also matches part of `tasks` and `run_task`. When you want only `task` standing alone as a word, add `-w` (`--word-regexp`).

```console
$ rg -n task src/acme/tasks.py
11:def run_task(name, config=None):
17:            config["tasks"][name]["cmd"], shell=True, timeout=timeout
20:        raise TaskError(f"task {name} timed out after {timeout}s")
25:def list_tasks(config=None):
27:    return sorted(config.get("tasks", {}))
$ rg -nw task src/acme/tasks.py
20:        raise TaskError(f"task {name} timed out after {timeout}s")
```

With `-w`, a match is accepted only where the characters before and after it are not word characters (alphanumerics, `_`, Japanese characters, and so on). `rg` treats the pattern as if it were surrounded by word boundaries on both sides. Even if the pattern contains `|`, the whole pattern is surrounded.

```console
$ rg -nw 'a|time' src/acme/utils.py
1:import time
18:            time.sleep(delay)
```

**Japanese characters all count as word characters, so `-w` on Japanese text hardly matches anything.** Notes on searching for Japanese words are in [Unicode and searching Japanese text](unicode.md).

## `-x`: match the whole line

`-x` (`--line-regexp`) selects only the lines where the pattern matches from the start of the line to its end.

```console
$ rg -n test Makefile
1:.PHONY: build test clean
6:test:
7:	pytest -q
$ rg -nx 'test:' Makefile
6:test:
```

In the first command, three lines that contain `test` matched (the `.PHONY` line, the target, and the `pytest` line). The second narrowed the result down to the one line that is just `test:`. If you pass an empty pattern, as in `rg -nx '' Makefile`, you select only the empty lines.

## `-v`: select the lines that do not match

`-v` (`--invert-match`) selects the lines that do not match the pattern. You can use it when you want to see the contents without the blank lines.

```console
$ rg -vn '^$' Makefile
1:.PHONY: build test clean
3:build:
4:	python -m build
6:test:
7:	pytest -q
9:clean:
10:	rm -rf build dist
```

Combined with `-c`, it counts the lines that do not match.

```console
$ rg -vc '^$' Makefile
7
```

**Combining `-v` with `-l` does not give you a list of the files that do not contain the pattern.** `-l` prints the files that have a matching line, so `-v -l` prints the files that have even one line that does not match the pattern. If you want the files that do not contain `TODO`, use `--files-without-match`.

```console
$ rg -vl TODO src
src/acme/__init__.py
src/acme/server.py
src/acme/config.py
src/acme/utils.py
src/acme/tasks.py
$ rg --files-without-match TODO src
src/acme/__init__.py
src/acme/tasks.py
src/acme/utils.py
```

The first command printed all five files, each of which has a line without `TODO`. A file that contains `TODO` also always has lines that do not. The second printed only the three files that do not contain `TODO` ([`-c` / `-l` / `--files-without-match` / `-q`: print only counts and whether there is a match](../output/summary.md)).
