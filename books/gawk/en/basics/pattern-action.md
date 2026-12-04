# Patterns and actions: process only the lines that match

Suppose you want to see only the failed requests in an access log. `grep` can select lines, but to compare the value of a column, as in "lines where column 9 is 400 or more," you need awk.

```console
$ gawk '$9 >= 400' access.log
192.0.2.10 - - [04/Dec/2026:09:01:13 +0900] "GET /missing.html HTTP/1.1" 404 512
198.51.100.7 - - [04/Dec/2026:09:02:45 +0900] "POST /api/login HTTP/1.1" 500 128
```

`$9 >= 400` is the pattern. Because the action is omitted, the lines for which the pattern is true are printed as they are. `$9` refers to column 9.

## Only an action, only a pattern

Omitting the action is the same as writing `{ print }`. Conversely, if you omit the pattern, the action runs on every line.

```console
$ gawk '{ print $1 }' access.log | head -3
192.0.2.10
192.0.2.11
192.0.2.10
```

`print` with no arguments prints the whole line.

## Combining conditions

A pattern can use comparison operators together with `&&` (and), `||` (or), and `!` (not).

```console
$ gawk '$9 == 200 && $10 > 5000 { print $7, $10 }' access.log
/index.html 5120
/index.html 5120
/logo.png 20480
$ gawk '$1 == "198.51.100.7" || $9 == 404' access.log
192.0.2.10 - - [04/Dec/2026:09:01:13 +0900] "GET /missing.html HTTP/1.1" 404 512
198.51.100.7 - - [04/Dec/2026:09:02:45 +0900] "POST /api/login HTTP/1.1" 500 128
198.51.100.7 - - [04/Dec/2026:09:05:02 +0900] "POST /api/login HTTP/1.1" 200 256
```

When you compare against a string, enclose it in double quotes.

**If you remove the quotes from `"198.51.100.7"` on the right-hand side, gawk does not report an error.** It reads `198.51.100.7` as the numbers `198.51`, `.100`, and `.7` placed side by side, and builds a different string, `198.510.10.7`. The comparison is always false, so nothing is selected.

```console
$ gawk 'BEGIN { x = 198.51.100.7; print x }'
198.510.10.7
$ gawk '$1 == 198.51.100.7' access.log
```

## Selecting with regular expressions

A regular expression enclosed in slashes is also a pattern. It is true if any part of the line matches the regular expression.

```console
$ gawk '/login/' access.log
198.51.100.7 - - [04/Dec/2026:09:02:45 +0900] "POST /api/login HTTP/1.1" 500 128
198.51.100.7 - - [04/Dec/2026:09:05:02 +0900] "POST /api/login HTTP/1.1" 200 256
$ gawk '$7 ~ /\.html$/ { print $7 }' access.log
/index.html
/about.html
/missing.html
/index.html
/about.html
```

`~` is the operator that tests whether the left-hand side matches the regular expression on the right. `$7 ~ /\.html$/` means "column 7 ends with `.html`." How to write regular expressions is explained in [Regular expressions: select lines by pattern](../pattern/regexp.md).

## Listing several pairs

You can list as many pattern-action pairs as you like. Each time gawk reads a line, it checks all the pairs in order from the top. If the condition is true for several pairs, several actions run.

```console
$ gawk '$9 == 404 { print "missing:", $7 } $9 >= 500 { print "error:", $1 } $9 >= 400 { n++ } END { print n, "requests failed" }' access.log
missing: /missing.html
error: 198.51.100.7
2 requests failed
```

To spread a program over several lines, break the line inside the single quotes. The next example behaves the same as the one above.

```console
$ gawk '
  $9 == 404 { print "missing:", $7 }
  $9 >= 500 { print "error:", $1 }
  $9 >= 400 { n++ }
  END { print n, "requests failed" }
' access.log
missing: /missing.html
error: 198.51.100.7
2 requests failed
```

When a program grows long, write it in a file and pass it with `-f`. [`-f` / `-v` / `-F`: pass a program, variables, and a separator](../invoke/options.md) explains how.
