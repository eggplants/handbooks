# `-i` / `-S` / `-s`: choose how letter case is handled

By default, `rg` distinguishes uppercase from lowercase. If you search for `TODO`, `todo` and `Todo` do not match.

| Option | Meaning |
|---|---|
| `-s`, `--case-sensitive` | Distinguish case (the default) |
| `-i`, `--ignore-case` | Do not distinguish case |
| `-S`, `--smart-case` | Do not distinguish case if the pattern is all lowercase; distinguish it if the pattern contains an uppercase letter |

```console
$ rg -c todo README.md
$ rg -ic todo README.md
1
```

## `-S`: switch by how you write the pattern

`-S` (smart case) decides whether to distinguish case from the way the pattern is written. If the pattern has only lowercase letters, it does not distinguish; if it has even one uppercase letter, it does. This fits the habit of usually searching without caring about case and occasionally adding an uppercase letter to narrow the results.

```console
$ rg -S todo README.md
15:TODO: document the server mode.
$ rg -S Todo README.md; echo "exit=$?"
exit=1
```

`todo` is all lowercase, so it matched the `TODO` line. `Todo` contains an uppercase letter, so it did not match the `TODO` line.

Only literal characters in the pattern count as "containing an uppercase letter". A character class that a symbol stands for, such as `\S`, does not count. A pattern with no literals at all (`\w` alone, for example) is not treated as "all lowercase".

## The last one wins when you give several

When you write all three options together, the one written last takes effect. This order is what applies when you make `--smart-case` the default in a configuration file and override it with `-s` or `-i` on the command line ([Precedence of the configuration file and the command line](../config/precedence.md)).

```console
$ rg -is todo README.md; echo "exit=$?"
exit=1
$ rg -si todo README.md
15:TODO: document the server mode.
```

In `-is`, the last `-s` takes effect, so the search for `todo` distinguishes case and finds nothing. In `-si`, the last `-i` takes effect.

How case is handled for non-ASCII characters, such as full-width Latin letters, is explained in [Unicode and searching Japanese text](unicode.md).
