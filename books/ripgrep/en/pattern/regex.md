# Regular expression syntax

The syntax read by the default engine of `rg` is that of Rust's regex library. Unlike POSIX basic regular expressions (BRE) and extended regular expressions (ERE), it lets you use notations such as `\d`, `\w`, and `(?i)` as they are. Much of the syntax is shared with ERE. The official description of the syntax is at <https://docs.rs/regex/1/regex/#syntax>.

## Commonly used syntax

| Syntax | Meaning |
|---|---|
| `.` | Any one character except a newline |
| `\d`, `\w`, `\s` | A digit, a word character, whitespace (all of them cover the Unicode range) |
| `\D`, `\W`, `\S` | The negations of the three above |
| `^`, `$` | Start of line, end of line |
| `\b` | Word boundary |
| `[abc]`, `[^abc]`, `[a-z]` | Character classes |
| `[[:alpha:]]`, `[[:digit:]]` | POSIX character classes |
| `*`, `+`, `?` | Zero or more, one or more, zero or one |
| `{n}`, `{n,}`, `{n,m}` | Repetition counts |
| `*?`, `+?` | Match as little as possible |
| `(…)`, `(?:…)` | A group, a non-capturing group |
| `(?P<name>…)`, `(?<name>…)` | A named group |
| `(?i)`, `(?s)`, `(?x)` | Flags (ignore case, let `.` match a newline too, ignore whitespace and comments) |
| `\p{Greek}`, `\pL` | Unicode character categories and scripts |
| `\x{3042}`, `\u3042` | Specify a character by its code point |

`^` and `$` match the start and the end of each line, because `rg` searches line by line.

Write alternation as `a|b`; it matches `a` or `b`. It is not in the table because a `|` inside a table is read as a cell separator.

## Set operations in character classes

Inside a character class, you can write difference (`--`), intersection (`&&`), and symmetric difference (`~~`). The following example takes `\w` minus the digits to extract identifiers made of only letters and underscores.

```console
$ rg -o '[\w--\d]+_[\w--\d]+' src/acme/config.py
4:DEFAULT_PATH
7:load_config
7:DEFAULT_PATH
8:ACME_CONFIG
14:get_timeout
```

## Named groups and replacement

If you give a group a name, you can use that name in the replacement of `-r`.

```console
$ rg -o '(?P<k>\w+) = (?P<v>\d+)' -r '$k=$v' acme.toml
3:port=8080
7:timeout=120
11:timeout=60
15:timeout=300
```

The details of `-r` are in [`-o` / `-r`: extract and replace the matched part](../output/replace.md).

## Syntax that is not available

The default engine cannot use lookahead (`(?=…)`, `(?!…)`), lookbehind (`(?<=…)`, `(?<!…)`), or backreferences (`\1`). If you write them in a pattern, `rg` exits with an error without starting the search.

```console
$ rg '(?=x)'; echo "exit=$?"
rg: regex parse error:
    (?:(?=x))
       ^^^
error: look-around, including look-ahead and look-behind, is not supported

Consider enabling PCRE2 with the --pcre2 flag, which can handle backreferences
and look-around.
exit=2
$ rg '(\w)\1'; echo "exit=$?"
rg: regex parse error:
    (?:(\w)\1)
           ^^
error: backreferences are not supported

Consider enabling PCRE2 with the --pcre2 flag, which can handle backreferences
and look-around.
exit=2
```

Both errors suggest that you can handle the pattern by enabling `--pcre2`. How to use PCRE2 is explained in [`-P`: use lookahead and backreferences](pcre2.md).

## You cannot write `\n` for a newline

Because `rg` searches one line at a time, you cannot write `\n`, which stands for a newline, in the pattern.

```console
$ rg '\n'; echo "exit=$?"
rg: the literal "\n" is not allowed in a regex

Consider enabling multiline mode with the --multiline flag (or -U for short).
When multiline mode is enabled, new line characters can be matched.
exit=2
```

For a search that spans multiple lines, add `-U`, and you can write patterns that contain newlines ([`-U`: search across multiple lines](multiline.md)).
