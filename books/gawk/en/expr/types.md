# Strings and numbers: how types and comparisons work

When the two fields of `$1 > $2` are `10` and `9`, you expect the result to be true. But even with the same `10` and `9`, the result can be false, depending on how you write the comparison.

```console
$ echo '10 9' | gawk '{ print ($1 > $2), ($1 "" > $2 "") }'
1 0
$ gawk 'BEGIN { print ("10" < "9"), (10 < 9), ("10" < 9) }'
1 0 1
```

## Kinds of values

gawk values fall into three kinds: numbers, strings, and numeric strings (strnum).

| Value | Examples |
|---|---|
| Number | `10`, `3.14`, `0x11` (a constant in the source) |
| String | `"10"`, `"abc"`, `$1 ""` |
| Numeric string | A string that came from input and looks like a number (fields, values read with `getline`, values of `-v`, `ARGV`, elements of `split()`, and so on) |

A numeric string is compared as a number when the other operand is a number or a numeric string, and as a string otherwise.

## Comparison rules

The kinds of the two operands decide how a comparison works. If both are numbers or numeric strings, gawk compares them as numbers. Otherwise (when either one is a string), it compares them as strings. A number is converted to a string to match its string counterpart before the comparison.

```console
$ echo '1.0 1' | gawk '{ print ($1 == $2), ($1 == 1), ($1 == "1") }'
1 1 0
$ gawk 'BEGIN { print (1 == 1.0), ("1" == 1), ("1.0" == 1) }'
1 1 0
$ echo 'abc 9' | gawk '{ print ($1 > $2) }'
1
```

The fields `1.0` and `1` are both numeric strings, so they are equal as numbers. When you compare with a string constant, as in `$1 == "1"`, gawk compares them as strings, and `1.0` and `1` are not equal.

**If a value you want to compare as a number arrives as a string, the comparison is made in dictionary order.** Add 0, as in `$1 + 0`, to turn it into a number. To compare as strings, concatenate an empty string, as in `$1 ""`.

## Converting strings to numbers

When a string is used as a number, only the part that can be read as a number from the beginning is used. If not even one character can be read, the result is 0.

```console
$ gawk 'BEGIN { x = "3x"; print x + 0, +x, -x, x * 2; y = "abc"; print y + 0 }'
3 3 -3 6
0
```

Hexadecimal and octal numbers are interpreted when they are constants written in the program source. In input data, `0x1A` and `010` are read as decimal numbers by default. With `-n` (`--non-decimal-data`), they are interpreted in input as well.

```console
$ gawk 'BEGIN { print 0x11, 011 }'
17 9
$ echo '0x1A 010' | gawk '{ print $1 + 0, $2 + 0 }'
0 10
$ echo '0x1A 010' | gawk -n '{ print $1 + 0, $2 + 0 }'
26 8
```

## Uninitialized variables

A variable that has not been used is 0 as a number and an empty string as a string. That is why you can write `n++` in a summary without declaring or initializing the variable.

```console
$ gawk 'BEGIN { print length(x), x + 0, (x == 0), (x == "") }'
0 0 1 1
```

## Converting numbers to strings: `CONVFMT` and `OFMT`

The format used to turn a number into a string is set by `CONVFMT` (default `%.6g`). When `print` outputs a number directly, `OFMT` is used. Integer values use neither format and become strings as integers.

```console
$ gawk 'BEGIN { CONVFMT = "%.2g"; a = 3.14159; b = a ""; print b; OFMT = "%.3f"; print a, a "" }'
3.1
3.142 3.1
$ gawk 'BEGIN { print 0.1 + 0.2, (0.1 + 0.2 == 0.3), 1 / 3 }'
0.3 0 0.333333
```

Decimal additions are done in binary floating point. That is why `0.1 + 0.2` does not equal `0.3`. For calculations that cannot tolerate errors, such as amounts of money, work in whole numbers (count cents rather than dollars) or use [`-M`: calculate with arbitrary precision](../ext/mpfr.md) in Part 2.
