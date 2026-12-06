# `-t` / `-T`: filter by file type

You sometimes find yourself writing a glob such as `-g '*.py'` over and over. `-t` (`--type`) selects a file type by name. A file type is a name given to a commonly used combination of globs.

```console
$ rg --files -t py
src/acme/__init__.py
src/acme/config.py
src/acme/server.py
src/acme/tasks.py
src/acme/utils.py
tests/test_config.py
tests/test_tasks.py
$ rg --files -t md
README.md
docs/architecture.md
docs/ja/guide.md
```

`-T` (`--type-not`) excludes that type. You can repeat `-t` and `-T` any number of times.

```console
$ rg --files -T py -T md -T js -T css -T html
Makefile
acme.toml
assets/blob.dat
assets/logo.png
bin/acme-deploy
data/access.txt.bz2
data/access.txt.gz
data/access.txt.xz
data/access.txt.zst
data/big.txt
data/users.csv
docs/spec.pdf
legacy/crlf.txt
legacy/eucjp.txt
legacy/sjis.txt
legacy/utf16.txt
```

You can also write the name right after `-t`, as in `-tpy`.

## `--type-list`: the list of types

`rg` comes with more than 200 types built in. You can see the list with `--type-list`. A single type contains several extensions or special file names.

```console
$ rg --type-list | rg '^(py|js|md|markdown|toml):'
js: *.cjs, *.js, *.jsx, *.mjs, *.vue
markdown: *.markdown, *.md, *.mdown, *.mdwn, *.mdx, *.mkd, *.mkdn
md: *.markdown, *.md, *.mdown, *.mdwn, *.mdx, *.mkd, *.mkdn
py: *.py, *.pyi
toml: *.toml, Cargo.lock
```

Some types, such as `md` and `markdown`, have two names for the same globs.

## Files without an extension

A type is applied only to the file name. It does not look at the contents of the file (a shebang such as `#!/bin/sh`). So a shell script with no extension, like `bin/acme-deploy`, is not included in `-t sh`.

```console
$ rg --files -t sh; echo "exit=$?"
exit=1
```

## `all`: files that belong to some type

`-t all` refers to the files that belong to some type, and `-T all` refers to the files that belong to no type. You use it to find files that have no type.

```console
$ rg --files -T all
assets/blob.dat
assets/logo.png
bin/acme-deploy
```

The two binaries in `assets/` and the script with no extension are listed. These are files that a search with `-t` never covers in the first place.

## A name that does not exist

If you give the name of a type that does not exist, `rg` ends with an error.

```console
$ rg -t foo x; echo "exit=$?"
rg: unrecognized file type: foo
exit=2
```

Check the spelling of the name with `--type-list`.
