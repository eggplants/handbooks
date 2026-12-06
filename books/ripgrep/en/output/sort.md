# `--sort` / `--sortr`: set the sort order

The order of results that span several files can change from run to run. This is because `rg` searches the files in parallel on several threads and prints the results of the files that finish first. To fix the order of the results, specify a sort order.

```console
$ rg --sort path -c TODO
README.md:1
bin/acme-deploy:1
src/acme/config.py:1
src/acme/server.py:1
web/app.js:1
```

| Option | Meaning |
|---|---|
| `--sort CRITERION` | Sort in ascending order |
| `--sortr CRITERION` | Sort in descending order |

For the criterion, you can give `path` (path), `modified` (modification time), `accessed` (access time), or `created` (creation time). `none` does not sort. `accessed` and `created` are not available on some operating systems or file systems.

```console
$ rg --files --sort modified -g 'src/acme/*.py'
src/acme/__init__.py
src/acme/config.py
src/acme/utils.py
src/acme/tasks.py
src/acme/server.py
$ rg --files --sortr modified -g 'src/acme/*.py'
src/acme/server.py
src/acme/tasks.py
src/acme/utils.py
src/acme/config.py
src/acme/__init__.py
```

**When you specify a sort order, `rg` runs the search on only one thread.** This is because it has to arrange the results of the parallel searches to keep the order. The search becomes slower on a large repository. On a small repository, you often do not notice the difference.

When you do not need a fixed order and speed matters, do not specify one. If a program will process the results, you can also pass the output of `rg` to `sort`.
