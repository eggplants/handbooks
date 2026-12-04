# `print` / `printf`: format the output

You want to print a table with aligned columns. `print` just lays out the values as they are, and it cannot set widths or decimal places. `printf` prints with a format that you specify.

## `print`

When you separate the arguments of `print` with commas, it joins them with `OFS` (a space by default) and adds `ORS` (a newline by default) at the end. By changing these two variables, you change the separators of the output.

```console
$ gawk 'BEGIN { ORS = "|"; OFS = "-"; print "a", "b"; print "c" }'
a-b|c|
```

## `printf`

`printf` uses the same format as the `printf` of C. It does not add a newline automatically, so write `\n`.

```console
$ gawk 'BEGIN { printf "%d|%5d|%-5d|%05d|%x|%o|%e|%.3f|%s|%10s|%-10s|%c%c\n", 42, 42, 42, 42, 255, 8, 12345.678, 3.14159, "str", "right", "left", 65, "BCD" }'
42|   42|42   |00042|ff|10|1.234568e+04|3.142|str|     right|left      |AB
```

| Specifier | Meaning |
|---|---|
| `%d`, `%i` | Integer |
| `%f`, `%e`, `%g` | Decimal, exponential notation, the shorter of the two |
| `%s` | String |
| `%c` | The character for a number, the first character for a string |
| `%x`, `%o` | Hexadecimal, octal |
| `%5d`, `%-5d`, `%05d` | Width 5, right-aligned, left-aligned, zero-padded |
| `%.3f`, `%.5s` | Three digits after the decimal point, at most five characters of a string |
| `%*d`, `%.*f` | Pass the width or precision as an argument |
| `%%` | A literal `%` |

If you pass a string that is not a number to `%d`, only the leading digits are read. A fractional part is truncated.

```console
$ gawk 'BEGIN { printf "%d %d\n", "12abc", 3.99; printf "%*d|%.*f\n", 6, 42, 2, 3.14159 }'
12 3
    42|3.14
```

## Aligning Japanese text

When the locale is UTF-8, the width of `%s` is counted in characters. However, a full-width character occupies two columns on the screen, so if you mix full-width and half-width characters, the columns do not line up in a terminal.

```console
$ gawk 'BEGIN { printf "%5s|%-5s|\n", "あい", "あい" }'
   あい|あい   |
```

## When there are too few arguments

If there are fewer arguments than the format requires, gawk stops with a fatal error.

```console
$ gawk 'BEGIN { printf "%s\n" }'
gawk: cmd. line:1: fatal: not enough arguments to satisfy format string
	`%s
'
	 ^ ran out for this one
```

## Caution: a `>` in the arguments of `print` is a redirection

`print 3 > 2` is read as "write `3` to a file named `2`," not as "is 3 greater than 2?" To compare, enclose the expression in parentheses ([Operators: precedence and concatenation pitfalls](../expr/operators.md)).
