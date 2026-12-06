# `--debug`: find out why a file was excluded

A file that should be there does not show up in the search results. With `--debug`, `rg` writes to standard error which files it left out of the search and why.

```console
$ rg --debug SECRET 2>&1 | rg -o 'ignoring \./\.env.*original: "[^"]*"'
ignoring ./.env: Ignore(IgnoreMatch(Gitignore(Glob { from: Some("./.gitignore"), original: ".env"
```

The reason `.env` was left out is the rule `.env` in `./.gitignore`. The message says which rule of which file it matched.

You can tell the kind of reason from the form of the message.

| Output form | Reason |
|---|---|
| `Ignore(IgnoreMatch(Gitignore(...)))` | A rule in an ignore file (`from:` shows where the rule is) |
| `Ignore(IgnoreMatch(Hidden))` | A hidden file or hidden directory |
| `Ignore(IgnoreMatch(Types(...)))` | Does not meet the condition of `-t` or `-T` |
| `found binary data at offset N` | Binary (a NUL at the `N`th byte from the start) |

```console
$ rg --debug SECRET 2>&1 | rg -o 'ignoring \./\.git: .*'
ignoring ./.git: Ignore(IgnoreMatch(Hidden))
$ rg --debug SECRET 2>&1 | rg -o 'ignoring (assets|docs)/[^:]*: .*'
ignoring assets/blob.dat: found binary data at offset 37
ignoring assets/logo.png: found binary data at offset 8
ignoring docs/spec.pdf: found binary data at offset 915
```

The output of `--debug` is long. As above, it is easier to read if you merge it into standard output with `2>&1` and narrow it down with `rg` itself.

## Whether the configuration is read

Besides file filtering, `--debug` also prints whether a configuration file was read, which of standard input and the current directory was chosen when the path was omitted, and the number of threads used.

```console
$ rg --debug TODO 2>&1 | rg -o 'heuristic chose.*'
heuristic chose to search ./
$ rg --debug TODO 2>&1 | rg -o 'RIPGREP_CONFIG_PATH.*'
RIPGREP_CONFIG_PATH environment variable is not set, therefore not reading any config file
```

## `--trace`: even more detail

`--trace` prints the internal workings of the search in addition to what `--debug` prints. It includes performance-related information, such as which search method was used ([How PCRE2 changes the speed](../performance/pcre2-speed.md)). For everyday investigation, `--debug` is enough.
