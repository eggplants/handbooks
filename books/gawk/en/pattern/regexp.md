# Regular expressions: select lines by pattern

To select only the URLs that end in `.html` from the access log, "contains `html`" is not enough: it also picks up other files that have `html` somewhere in their names. The tool for selecting by the shape of a string is the regular expression.

## Basic syntax

A regular expression enclosed in slashes is true if the line (`$0`) matches it. To apply it to a specific field, name the left-hand side with `~`. To select what does not match, use `!~`.

```console
$ gawk '/^198/' access.log | head -1
198.51.100.7 - - [04/Dec/2026:09:02:45 +0900] "POST /api/login HTTP/1.1" 500 128
$ gawk '$7 ~ /\.html$/ { print $7 }' access.log | head -2
/index.html
/about.html
$ gawk '$7 !~ /\.html$/ { print $7 }' access.log
/api/login
/logo.png
/api/login
```

The following symbols are available.

| Symbol | Meaning |
|---|---|
| `.` | Any single character |
| `^`, `$` | Start, end |
| `[abc]`, `[^abc]` | One character that is in the set, one that is not |
| `[[:digit:]]` | A character class (`alpha`, `upper`, `space`, and so on) |
| `*`, `+`, `?` | The preceding item zero or more times, one or more times, zero or one time |
| `{n,m}` | The preceding item at least n and at most m times |
| <code>a&#124;b</code> | a or b |
| `( )` | Grouping |

## `gawk` extensions

gawk also supports the following escapes, which let you write tests for word boundaries and whitespace concisely.

| Symbol | Meaning |
|---|---|
| `\<`, `\>` | Start, end of a word |
| `\y` | Word boundary |
| `\w`, `\W` | A character that can be part of a word, one that cannot |
| `\s`, `\S` | Whitespace, a character that is not whitespace |

```console
$ printf 'foo bar\nfoobar\nbar foo\n' | gawk '/\<foo\>/'
foo bar
bar foo
$ printf 'one two\n' | gawk '{ gsub(/\w+/, "[&]"); print }'
[one] [two]
```

## Regular expressions built from strings

You can also build a regular expression from a string variable or expression. Before the string is used as a regular expression, it is first interpreted once as a string with escape sequences. Write each backslash twice.

```console
$ gawk 'BEGIN { print ("axb" ~ "a.b"), ("axb" ~ "a\\.b"), ("a.b" ~ "a\\.b") }'
1 0 1
```

As a string, `"a\\.b"` becomes `a\.b`, and as a regular expression it means `a`, a literal `.`, and `b`.

## `IGNORECASE`: ignore case

If you set `IGNORECASE` to a nonzero value, both regular expression matching and string comparison stop distinguishing between uppercase and lowercase.

```console
$ gawk 'BEGIN { IGNORECASE = 1 } /ALICE/' staff.txt
alice 4.00 10
```

## The regular expression engine: MinRX

Since gawk 5.4.0, the default regular expression engine is MinRX. MinRX matches by the longest-match rule of POSIX. It also supports non-greedy quantifiers (`+?`, `*?`). To go back to the previous engine, run gawk with a value set in the environment variable `GAWK_GNU_MATCHERS`.

```console
$ gawk 'BEGIN { match("aaa", /a+?/); print RLENGTH }'
1
$ GAWK_GNU_MATCHERS=1 gawk 'BEGIN { match("aaa", /a+?/); print RLENGTH }'
3
```

**The same regular expression can give different results depending on the engine.** In this example, the default MinRX reads `a+?` as non-greedy and matches only one character, while the previous engine reads `a+?` as `a+` repeated zero or one times and matches three characters. Other awks have no non-greedy quantifiers, so do not rely on `+?` in scripts that must run in other environments too.

The previous engine is scheduled for removal in a future version. `README_d/README.matchers` in the distribution says to report any differences you find with `gawkbug`.
