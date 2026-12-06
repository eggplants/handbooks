# `-g` / `-G` / `--iglob`: filter with globs

Besides the automatic filtering, you can narrow down the files to search with globs on the command line. `-g` (`--glob`) takes a glob that follows the same rules as `.gitignore`.

```console
$ rg --files -g '*.py'
tests/test_config.py
tests/test_tasks.py
src/acme/__init__.py
src/acme/config.py
src/acme/server.py
src/acme/tasks.py
src/acme/utils.py
```

Put globs in single quotes so that the shell does not expand them.

## Exclude with `!`

If you put `!` at the start of a glob, it excludes the files that match. `-G` (`--glob-not`) means the same thing without writing the `!`.

```console
$ rg --files -g '*.py' -g '!tests/'
src/acme/__init__.py
src/acme/config.py
src/acme/server.py
src/acme/tasks.py
src/acme/utils.py
$ rg --files -G '*.py' | wc -l
23
```

The second command counted the files other than `.py` files.

## Writing globs

| Glob | Meaning |
|---|---|
| `*.py` | Files whose names end in `.py` (at any depth) |
| `tests/` | Directories named `tests` |
| `src/**/*.py` | `.py` files under `src` (at any depth) |
| `{src,tests}/*.py` | `.py` files directly inside `src` or `tests` |
| `!*.md` | Exclude `.md` files |

To specify everything inside a directory, write `foo/**` rather than `foo`. `foo` matches only the name of the directory, not the files below it.

## The last one wins when they overlap

When there are several globs, the one written later takes precedence. `-g '!*.py' -g '*.py'` includes `.py` files, and `-g '*.py' -g '!*.py'` excludes `.py` files.

```console
$ rg --files -g '!*.py' -g '*.py'
src/acme/__init__.py
src/acme/server.py
src/acme/config.py
src/acme/tasks.py
src/acme/utils.py
tests/test_config.py
tests/test_tasks.py
$ rg --files -g '*.py' -g '!*.py'
```

**If there is even one glob that is not an exclusion, only the files that match one of the non-exclusion globs are searched.** This is why specifying just `-g '*.py'` removes every file other than `.py` files. A glob written only with `!` merely adds something to exclude and does not affect the other files.

## Globs take precedence over ignore files

A glob given with `-g` takes precedence over the rules of ignore files. `*.log` is ignored by `.gitignore`, but it is searched if you specify it with `-g`. The same goes for hidden files.

```console
$ rg --files -g '*.log'
logs/app.log
$ rg --files -g '.env'
.env
```

**To search inside an ignored directory with `-g`, the glob must match the directory itself too.** This is because `rg` judges the name of a directory first and does not go inside if it is ignored. `build/` is ignored, so `build/*` alone does not get inside.

```console
$ rg --files -g 'build/*'
$ rg --files -g 'build' -g 'build/*'
build/bundle.js
```

Sometimes it is simpler to turn off the ignore rules altogether (`--no-ignore -g 'build/*'`).

## `--iglob`: ignore case

`-g` distinguishes uppercase from lowercase. `--iglob` matches without distinguishing them. With `--glob-case-insensitive`, all globs stop distinguishing.

```console
$ rg --files -g '*.PY'; echo "exit=$?"
exit=1
$ rg --files --iglob '*.PY'
tests/test_config.py
tests/test_tasks.py
src/acme/__init__.py
src/acme/config.py
src/acme/server.py
src/acme/tasks.py
src/acme/utils.py
```
