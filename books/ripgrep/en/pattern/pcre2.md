# `-P`: use lookahead and backreferences

You want to extract only the number right after `timeout =` in the configuration file. To get the number alone, without `timeout =` itself, you need a lookbehind, which expresses the condition "the position that has `timeout =` just before it". The default engine has no lookbehind, so switch to PCRE2 with `-P` (`--pcre2`).

```console
$ rg -P -o '(?<=timeout = )\d+' acme.toml
7:120
11:60
15:300
```

PCRE2 supports lookahead (`(?=…)`, `(?!…)`), lookbehind (`(?<=…)`, `(?<!…)`), and backreferences (`\1`).

## Backreferences: find repeated words

This is an example of finding places in a text where the same word was written twice in a row (`the the`). `(\w+) \1` matches where the string that matched group 1 appears again after a space.

```console
$ rg -P '(\w+) \1' docs/architecture.md
3:acme reads the the configuration file once at startup. Each task is a shell
9:- `acme.tasks` runs a task and measures how long it took.
```

The `it took` line matched as well as the `the the` line. This is because `(\w+)` can match just the last `t` of `it`. Adding word boundaries narrows the result to repetition of whole words.

```console
$ rg -P '\b(\w+) \1\b' docs/architecture.md
3:acme reads the the configuration file once at startup. Each task is a shell
```

## Lookahead: search with a condition

You can also write negative conditions with lookahead, such as finding `TODO` only on lines that do not start with a comment symbol.

```console
$ rg -P '^(?!#).*TODO' README.md
15:TODO: document the server mode.
```

## `--engine`: choose the engine

`-P` is a shorthand for an option that chooses the engine. With `--engine`, you can choose among three values.

| Value | Meaning |
|---|---|
| `--engine default` | Use the default engine |
| `--engine pcre2` | Use PCRE2 (the same as `-P`) |
| `--engine auto` | Use the default engine if it can compile the pattern, and PCRE2 if it cannot |

`auto` chooses PCRE2 when the pattern cannot be read by the default engine, as with a lookahead. If PCRE2 is not built in, there is only one engine to choose, so specifying it changes nothing. The official manual notes that the criterion for choosing may change in future versions.

```console
$ rg --engine auto -o '(?<=port = )\d+' acme.toml
3:8080
$ rg --engine default -o '(?<=port = )\d+' acme.toml; echo "exit=$?"
rg: regex parse error:
    (?:(?<=port = )\d+)
       ^^^^
error: look-around, including look-ahead and look-behind, is not supported

Consider enabling PCRE2 with the --pcre2 flag, which can handle backreferences
and look-around.
exit=2
```

The older option `--auto-hybrid-regex`, which does the same thing, is deprecated and has been replaced by `--engine auto`.

## When PCRE2 is not built in

PCRE2 can be used only when it is built in as a build feature. If `features:` in `rg --version` shows `-pcre2`, `-P` causes an error. Only the following example was run with an `rg` that was built without PCRE2.

```console
$ rg -P '(\w{10})\1'
rg: PCRE2 is not available in this build of ripgrep
```

You can check the PCRE2 version of the `rg` you are using with `--pcre2-version`.

```console
$ rg --pcre2-version
PCRE2 10.45 is available (JIT is available)
```

Adding `-P` can change the speed of the search. Depending on the pattern, it can be slower or faster ([How PCRE2 changes the speed](../performance/pcre2-speed.md)).
