# Exit status

The exit status `rg` returns when it finishes tells you the result of the search. Use this value when a shell script branches on the result.

| Exit status | Meaning |
|---|---|
| 0 | One or more matching lines were found |
| 1 | No matching line was found |
| 2 | An error occurred |

```console
$ rg TODO README.md > /dev/null; echo "exit=$?"
exit=0
$ rg nothing-matches README.md; echo "exit=$?"
exit=1
$ rg 'load_config(' README.md; echo "exit=$?"
rg: regex parse error:
    (?:load_config()
    ^
error: unclosed group
exit=2
```

The third command ended with exit status 2 before the search started, because the pattern is not a valid regular expression.

## Exit status 2 even when there are matches

**If an error occurs during the search, the exit status is 2 even when matching lines were found.** Examples are a directory you have no permission to read, and a path that does not exist.

```console
$ rg TODO src locked; echo "exit=$?"
rg: locked: Permission denied (os error 13)
src/acme/config.py
8:    # TODO: support the ACME_CONFIG environment variable

src/acme/server.py
28:    # TODO: shut down gracefully on SIGTERM
exit=2
```

The error message goes to standard error, and the results that were found go to standard output. If a shell script looks only at the exit status, as in `if rg ...`, it treats the run as a failure even though results were found. Be careful when you search a place that may contain directories you have no permission for. `--no-messages` only silences the messages; the exit status stays 2.

```console
$ rg --no-messages TODO src locked; echo "exit=$?"
src/acme/config.py
8:    # TODO: support the ACME_CONFIG environment variable

src/acme/server.py
28:    # TODO: shut down gracefully on SIGTERM
exit=2
```

## `-q`: print nothing and return only whether there was a match

With `-q` (`--quiet`), `rg` prints nothing. As soon as it finds one matching line, it stops searching and exits with status 0. Use it when you only need to know whether there is a match, as in a conditional.

```console
$ if rg -q FIXME src; then echo "FIXME remains"; fi
FIXME remains
```

With `-q`, if a match is found, the exit status is 0 even if an error occurred during the search.

```console
$ rg -q TODO locked src; echo "exit=$?"
rg: locked: Permission denied (os error 13)
exit=0
```

The error message was printed, yet the exit status is 0. The output of messages and the exit status are decided separately.
