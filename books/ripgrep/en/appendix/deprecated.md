# Deprecated options

The following options are deprecated and have been replaced by new ones. They still work in 16.0.0, but they may be removed in a future version.

| Deprecated option | Replacement | Meaning |
|---|---|---|
| `--auto-hybrid-regex` | `--engine auto` | Use PCRE2 only when the default engine cannot read the pattern |
| `--no-pcre2-unicode` | `--no-unicode` | Turn off Unicode handling in PCRE2 |
| `--sort-files` | `--sort path` | Sort the results by path in ascending order |

`--sort-files`, like `--sort path`, runs the search on one thread ([`--sort` / `--sortr`: set the sort order](../output/sort.md)).

```console
$ rg --auto-hybrid-regex -o '(?<=port = )\d+' acme.toml
3:8080
$ rg --engine auto -o '(?<=port = )\d+' acme.toml
3:8080
```

The two commands gave the same result.
