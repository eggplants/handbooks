# `--files` / `--in`: work with the list of search targets

Sometimes you only want to know which files would be search targets, without searching. Other times you want to narrow down the files to search with another command first. `--files` prints the list, and `--in` takes a list.

## `--files`: list the search targets

With `--files`, `rg` does not search the files. It prints the paths of the files that are search targets instead. You do not pass a pattern. Filters such as `-g`, `-t`, and `-u` still apply.

```console
$ rg --files -t py
src/acme/__init__.py
src/acme/config.py
src/acme/server.py
src/acme/tasks.py
src/acme/utils.py
tests/test_config.py
tests/test_tasks.py
```

The order can change from run to run. To fix it, add `--sort path`. `--sortr path` reverses the order ([`--sort` / `--sortr`: set the sort order](../output/sort.md)).

```console
$ rg --files --sort path -g '*.py'
src/acme/__init__.py
src/acme/config.py
src/acme/server.py
src/acme/tasks.py
src/acme/utils.py
tests/test_config.py
tests/test_tasks.py
```

The list includes binary files, because a binary file cannot be recognized until its contents are read ([Automatic filtering](automatic.md)).

To handle paths safely even when they contain spaces or newlines, separate them with NULs by using `-0` (`--null`), and pass them to `xargs -0`.

```console
$ rg --files -0 | xargs -0 wc -l | tail -1
 40333 total
```

## `--in`: pass a list of paths

`--in` takes the paths to search from a file that has one path per line. It is treated the same as if you had listed the paths as arguments. If you pass `-`, it reads from standard input.

```console
$ printf 'src/acme/tasks.py\nweb/app.js\n' > list.txt
$ rg --in list.txt -n 'time|TODO'
web/app.js
11:// TODO: show the elapsed time of each task

src/acme/tasks.py
2:import time
4:from .config import get_timeout, load_config
13:    timeout = get_timeout(config, name)
14:    started = time.time()
17:            config["tasks"][name]["cmd"], shell=True, timeout=timeout
20:        raise TaskError(f"task {name} timed out after {timeout}s")
21:    # FIXME: log the elapsed time somewhere
22:    return result.returncode, time.time() - started
$ git ls-files '*.py' | rg --in - -c def
tests/test_tasks.py:2
tests/test_config.py:2
src/acme/utils.py:2
src/acme/tasks.py:2
src/acme/config.py:2
src/acme/server.py:2
```

The second command made only the `.py` files that Git manages the search targets. You can use this when you want to decide the targets by a criterion other than the filtering of `rg`.

Like a file whose name you pass directly, a path passed with `--in` is not subject to the rules of `.gitignore` or hidden files.

```console
$ printf '.env\n' | rg --in - SECRET
1:SECRET_KEY=not-a-real-secret
```

`--in0` is the option that uses NUL, not a newline, as the separator. It can be used even when file names contain newlines, in combination with NUL-separated output.

```console
$ git ls-files -z '*.py' | rg --in0 - -c def
tests/test_tasks.py:2
src/acme/tasks.py:2
tests/test_config.py:2
src/acme/config.py:2
src/acme/utils.py:2
src/acme/server.py:2
```
