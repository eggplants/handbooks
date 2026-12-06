# `-e` / `-f`: pass multiple patterns

You want to look for `TODO` and `FIXME` at the same time. Pass two patterns with `-e`, and you get the lines that match either one.

```console
$ rg -e TODO -e FIXME src
src/acme/config.py
8:    # TODO: support the ACME_CONFIG environment variable

src/acme/server.py
28:    # TODO: shut down gracefully on SIGTERM

src/acme/utils.py
15:        except Exception as exc:  # FIXME: catch narrower exceptions

src/acme/tasks.py
21:    # FIXME: log the elapsed time somewhere
```

Writing `rg 'TODO|FIXME'` gives the same result, because `rg` treats the patterns passed with `-e` as one regular expression joined with `|`. When the number of patterns grows, separate `-e` options are easier to add to and remove from later.

When you use `-e`, the first argument is no longer read as the pattern but as a path to search. In `rg -e TODO src bin`, `src` and `bin` are both paths.

## `-f`: read patterns from a file

When you have many patterns, put one pattern per line in a file and pass it with `-f`.

```console
$ printf 'TODO\nFIXME\n' > patterns.txt
$ rg -f patterns.txt src
src/acme/config.py
8:    # TODO: support the ACME_CONFIG environment variable

src/acme/server.py
28:    # TODO: shut down gracefully on SIGTERM

src/acme/tasks.py
21:    # FIXME: log the elapsed time somewhere

src/acme/utils.py
15:        except Exception as exc:  # FIXME: catch narrower exceptions
```

If you pass `-` instead of a file, the patterns are read from standard input.

```console
$ printf 'TODO\nFIXME\n' | rg -f - src
src/acme/config.py
8:    # TODO: support the ACME_CONFIG environment variable

src/acme/server.py
28:    # TODO: shut down gracefully on SIGTERM

src/acme/tasks.py
21:    # FIXME: log the elapsed time somewhere

src/acme/utils.py
15:        except Exception as exc:  # FIXME: catch narrower exceptions
```

You can combine any number of `-e` and `-f` options.

**If the pattern file contains a blank line, it matches every line.** An empty pattern matches any line. If a blank line slips into the middle or the end of the file, every line of every search target is printed.

```console
$ printf 'TODO\n\nFIXME\n' > patterns2.txt
$ rg -c -f patterns2.txt src/acme/__init__.py
3
$ wc -l < src/acme/__init__.py
3
```

`src/acme/__init__.py` has neither `TODO` nor `FIXME`, but all three of its lines matched. When you create a pattern file, it is safe to remove blank lines with something like `grep -v '^$'`.

If you pass an empty file (such as `-f /dev/null`), there are zero patterns, and nothing matches.
