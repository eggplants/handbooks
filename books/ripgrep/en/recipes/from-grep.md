# Moving from `grep` / `git grep`

If you type `grep`-style commands into `rg`, most of them work as they are. However, some options have the same name but a different meaning, and that is where you tend to trip.

## Correspondence with `grep`

| `grep` | `rg` |
|---|---|
| `grep -rn PAT .` | `rg PAT` (line numbers are added in a terminal), `rg -n PAT` at the end of a pipe |
| `grep -F STR` | `rg -F STR` |
| `grep -P PAT` | `rg -P PAT` |
| `grep --include='*.py'` | `rg -g '*.py'` or `rg -t py` |
| `grep --exclude-dir=DIR` | `rg -g '!DIR/'` (not needed if it is listed in `.gitignore`) |
| `grep -l PAT` | `rg -l PAT` |
| `grep -L PAT` | `rg --files-without-match PAT` |
| `grep -h PAT` | `rg -I PAT` |
| `grep -s PAT` | `rg --no-messages PAT` |
| `grep -z PAT` | `rg --null-data PAT` |
| `grep -Z -l PAT` | `rg -0 -l PAT` |

The extended regular expressions of `grep -E` are written in almost the same way as the regular expressions of the default engine of `rg`. `grep -E 'A|B'` is written `rg 'A|B'`.

## Options with the same name and a different meaning

**An option that `grep` uses for a different meaning does something else when you type it into `rg` as it is.** Some of them cause no error, so when the result is not what you expected, suspect the meaning of the options first.

| Option | `grep` | `rg` |
|---|---|---|
| `-r` | Search recursively | Replace the matched part and print it (`--replace`) |
| `-h` | Do not print file names | Show help |
| `-L` | Print files with no match | Follow symbolic links (`--follow`) |
| `-s` | Do not print error messages | Distinguish case (`--case-sensitive`) |
| `-z` | Search NUL-separated data | Search compressed files (`--search-zip`) |
| `-I` | Do not search binary files | Do not print file names (`--no-filename`) |
| `-U` | Treat files as binary | Search across multiple lines (`--multiline`) |

## Differences in regular expressions

`rg` reads a syntax close to extended regular expressions, not basic regular expressions (BRE). If you write with BRE habits, the meaning changes.

```console
$ rg -c 'TODO\|FIXME' src; echo "exit=$?"
exit=1
$ rg -c 'TODO|FIXME' src
src/acme/config.py:1
src/acme/server.py:1
src/acme/utils.py:1
src/acme/tasks.py:1
```

The first command was written to mean alternation in BRE (`\|`), but `rg` reads `\|` as a literal `|`, so nothing matches. `(` and `)` are also symbols for groups. Write a literal parenthesis as `\(`. A word boundary can be written with `\<` and `\>`, or with `\b`.

## Locale settings are ignored

`grep` changes how it handles characters by the locale setting (`LC_ALL`). `rg` does not follow the locale and always works in UTF-8 and Unicode. The trick of using `LC_ALL=C` to make `grep` faster is not needed with `rg`.

## Differences from `git grep`

`git grep` searches only the files that Git manages (tracks). `rg` searches the files in the working tree, so it also searches files you have not yet added with `git add`, unless they are listed in `.gitignore`.

```console
$ echo 'TODO: new' > new.py
$ git grep -l TODO
README.md
bin/acme-deploy
src/acme/config.py
src/acme/server.py
web/app.js
$ rg -l TODO | sort
README.md
bin/acme-deploy
new.py
src/acme/config.py
src/acme/server.py
web/app.js
$ git grep -l --untracked TODO
README.md
bin/acme-deploy
new.py
src/acme/config.py
src/acme/server.py
web/app.js
```

`git grep` did not find `new.py`. `rg` did. With `git grep --untracked`, `git grep` can search untracked files too.

Conversely, a file that is listed in `.gitignore` but tracked is searched by `git grep` and not by `rg`. To check, track an ignored log file with `git add -f`.

```console
$ echo 'TODO x' >> logs/app.log
$ git add -f logs/app.log
$ git grep -l TODO logs
logs/app.log
$ rg -l TODO logs; echo "exit=$?"
exit=1
```

Searching the files in the history of Git, or the contents of a specific commit, is the job of `git grep`. `rg` covers only the files in the working tree.

## When `rg` is not a good fit

For shell scripts that assume the command is installed everywhere and behaves the same way, `grep` is a better fit. `rg` does not follow the POSIX standard.
