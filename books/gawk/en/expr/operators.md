# Operators: precedence and concatenation pitfalls

The operators of awk are close to those of C. There is, however, no operator for string concatenation: placing two expressions side by side concatenates them. This brevity can lead to unexpected misreadings.

## Arithmetic and assignment

```console
$ gawk 'BEGIN { print 7 % 3, -7 % 3, 2 ^ 10, 2 ** 3, 2 ^ 3 ^ 2, int(7 / 2) }'
1 -1 1024 8 512 3
$ gawk 'BEGIN { x = 5; x += 2; x ^= 2; print x }'
49
```

`^` (and `**`, which is the same) is right-associative, so `2 ^ 3 ^ 2` is `2 ^ (3 ^ 2)`, which is 512. The result of `/` can be a fraction even between integers. To truncate it, use `int()`. The sign of the result of `%` is the same as that of the left operand.

## Concatenation

Placing two expressions side by side concatenates them as strings.

```console
$ gawk 'BEGIN { s = "a" "b" 1 + 2; print s }'
ab3
```

Concatenation has lower precedence than addition. `"b" 1 + 2` is read as `"b" (1 + 2)`, giving `ab3`.

**If you try to concatenate a negative number, it is read as a subtraction.** The first line of the next example shows this.

```console
$ gawk 'BEGIN { print 1 " " -1; print 1 " " (-1); print 1 -1 }'
1-1
1 -1
0
```

The first line is read as `1 " " - 1`. gawk treats the string `" "` as the number 0 and subtracts 1 from it, so the results `1` and `-1` are joined into `1-1`. Put a negative number in parentheses.

## The ternary operator and logical operators

`condition ? value1 : value2` selects a value depending on the condition. `&&` and `||` evaluate from the left and stop as soon as the result is determined.

```console
$ gawk '{ print $1, ($3 > 0 ? "overtime" : "regular") }' staff.txt
alice overtime
bob regular
carol overtime
dave regular
erin overtime
$ gawk '$3 > 0 && $2 >= 4.5' staff.txt
carol 4.50 22
erin 5.00 12
```

## A pitfall of increment

`x++` and `++x` return different values, and using them several times in one expression makes the result depend on the order of evaluation.

```console
$ gawk 'BEGIN { x = 49; print x++ + ++x, x }'
100 51
```

The result of this example depends on the gawk implementation. Avoid updating the same variable several times in one expression.

## `>` inside `print`

A `>` written in the arguments of `print` is read as an output redirection, not as a comparison.

```console
$ gawk 'BEGIN { print 3 > 2 }'
$ cat 2
3
$ gawk 'BEGIN { print (3 > 2) }'
1
```

The first example wrote `3` to a file named `2`, not to standard output. To print the result of a comparison, put it in parentheses.
