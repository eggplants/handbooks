# `rg PATTERN`: search the current directory

You want a list of the `TODO`s in the source. If you pass only a pattern, `rg` searches every file under the current directory that qualifies as a search target.

```console
$ rg TODO
README.md
15:TODO: document the server mode.

bin/acme-deploy
7:# TODO: roll back on failure

src/acme/config.py
8:    # TODO: support the ACME_CONFIG environment variable

src/acme/server.py
28:    # TODO: shut down gracefully on SIGTERM

web/app.js
11:// TODO: show the elapsed time of each task
```

The output is grouped by file. The path of the file appears on its own line, and below it the matching lines follow in the form `line number:line content`. In a terminal, the matched part is colored.

The pattern is a regular expression. To look for function definitions, you can write `def` followed by `\w+`, which stands for a word.

```console
$ rg 'def \w+' src
src/acme/config.py
7:def load_config(path=DEFAULT_PATH):
14:def get_timeout(config, name):

src/acme/server.py
11:    def do_GET(self):
23:def serve(config=None):

src/acme/tasks.py
11:def run_task(name, config=None):
25:def list_tasks(config=None):

src/acme/utils.py
4:def format_duration(seconds):
11:def retry(func, attempts=3, delay=1.0):
```

## Put the pattern in shell quotes

If the pattern contains a space or a character such as `(`, `*`, or `|`, the shell interprets it first. It is a good habit to always put the pattern in single quotes.

Even inside quotes, `(` is treated as a regular expression symbol. If you try to find calls to the function with `load_config(`, the pattern is an unclosed group, and you get an error.

```console
$ rg 'load_config('
rg: regex parse error:
    (?:load_config()
    ^
error: unclosed group
```

To search for `(` as a literal character, write `\(`. To treat every regular expression symbol as a literal character, add `-F` ([`-F`: search for a literal string](../pattern/fixed-strings.md)).

```console
$ rg 'load_config\(' src
src/acme/config.py
7:def load_config(path=DEFAULT_PATH):

src/acme/tasks.py
12:    config = config or load_config()
26:    config = config or load_config()

src/acme/server.py
24:    config = config or load_config()
$ rg -F 'load_config(' src
src/acme/config.py
7:def load_config(path=DEFAULT_PATH):

src/acme/server.py
24:    config = config or load_config()

src/acme/tasks.py
12:    config = config or load_config()
26:    config = config or load_config()
```

## Patterns that start with `-`

If a pattern starts with `-`, `rg` interprets it as an option. To tell it that the argument is a pattern, put `-e` in front of it or insert `--`.

```console
$ rg -e -foo
$ rg -- -foo
```

Neither command prints anything, because no line contains `-foo`. `-e` is also what you use to pass multiple patterns ([`-e` / `-f`: pass multiple patterns](../pattern/multiple.md)).

## Letter case matters

By default, matching is case-sensitive. If you search for `TODO` and then type `todo`, it does not match. Add `-i` to stop distinguishing them ([`-i` / `-S` / `-s`: choose how letter case is handled](../pattern/case.md)).

```console
$ rg todo
$ rg -i todo src
src/acme/config.py
8:    # TODO: support the ACME_CONFIG environment variable

src/acme/server.py
28:    # TODO: shut down gracefully on SIGTERM
```

The first command ended without printing anything. [Exit status](exit-status.md) explains the exit status when no line matches.
