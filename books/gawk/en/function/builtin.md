# Built-in functions: strings and time

This page gathers the functions for jobs such as converting the names in a roster to uppercase, or turning a date string into seconds and adding days.

## String functions

```console
$ gawk 'BEGIN { s = "Hello, World"; print length(s), toupper(s), tolower(s), substr(s, 8), index(s, "World") }'
12 HELLO, WORLD hello, world World 8
```

| Function | Description |
|---|---|
| `length(s)` | Number of characters. Without an argument, it uses `$0` |
| `substr(s, start, length)` | Substring. The start is counted from 1, and if you omit the length, the substring runs to the end |
| `index(s, t)` | The position where `t` first appears (0 if it does not) |
| `toupper(s)`, `tolower(s)` | Convert to uppercase, lowercase |
| `sprintf(format, …)` | Returns the result of `printf` as a string without printing it |
| `split(s, array, separator)` | Splits the string and stores the pieces in an array |
| `sub()`, `gsub()`, `gensub()` | Replacement (next page) |

If the start of `substr()` is less than 1, gawk treats it as 1. When the start is beyond the length of the string, or the length is negative, the result is an empty string.

```console
$ gawk 'BEGIN { print substr("hello", 0, 2) "|" substr("hello", -1) "|" substr("hello", 10) "|" substr("hello", 2, -1) "|" }'
he|hello|||
```

When the locale is UTF-8, `length()`, `substr()`, and `index()` work in units of characters.

```console
$ gawk 'BEGIN { print length("日本語"), substr("日本語テキスト", 2, 3), index("日本語", "語") }'
3 本語テ 3
```

## Numeric functions

You can use `int()` (truncation), `sqrt()`, `exp()`, `log()`, `sin()`, `cos()`, `atan2()`, `rand()`, and `srand()`.

```console
$ gawk 'BEGIN { print int(-3.7), int("4.9x"), sqrt(16), atan2(0, -1) }'
-3 4 4 3.14159
```

`rand()` returns a random number that is at least 0 and less than 1. If you set the seed with `srand(seed)`, the same sequence of random numbers is reproduced. The return value of `srand()` is the previous seed.

```console
$ gawk 'BEGIN { srand(1); a = rand(); srand(1); b = rand(); print (a == b); print srand(5), srand() }'
1
1 5
```

## Time functions

`systime()` returns the number of seconds since midnight (UTC) on January 1, 1970. `mktime()` converts a date-and-time string to seconds, and `strftime()` converts seconds to a date-and-time string.

```console
$ gawk 'BEGIN { t = mktime("2026 12 04 09 30 00"); print t; print strftime("%Y-%m-%d %H:%M:%S", t); print strftime("%a %b %e", t) }'
1796344200
2026-12-04 09:30:00
Fri Dec  4
```

The argument of `mktime()` is a string of the form `year month day hour minute second`, separated by spaces, and it is interpreted in the local time zone. If you pass 1 as the third argument of `strftime()`, the output is in UTC.

```console
$ gawk 'BEGIN { print strftime("%Y-%m-%dT%H:%M:%S%z", 1796344200, 1) }'
2026-12-04T00:30:00+0000
$ gawk 'BEGIN { print strftime("%Y-%m-%d", mktime("2026 12 04 00 00 00") + 86400 * 30) }'
2027-01-03
```

To add to a date, add seconds. The default format used when you omit the format of `strftime()` is stored in `PROCINFO["strftime"]`.

```console
$ gawk 'BEGIN { print PROCINFO["strftime"] }'
%a %b %e %H:%M:%S %Z %Y
```

## Bitwise functions

You can use `and()`, `or()`, `xor()`, `lshift()`, `rshift()`, and `compl()`.

```console
$ gawk 'BEGIN { print and(12, 10), or(12, 10), xor(12, 10), lshift(1, 4), rshift(256, 4) }'
8 14 6 16 16
```
