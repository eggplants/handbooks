# `BEGIN` / `END`: the first step in summarizing

How many people work overtime, and what is the total overtime pay? When you process a file one line at a time, the answer exists only after the last line has been read. awk has special patterns for this: `BEGIN` and `END`.

![`BEGIN` runs once before the input is read, and `END` runs once after it has been read](../images/begin-end.svg)

## `END`: print after reading everything

The action of `END` runs once, after all the input has been read. Accumulate values in variables during the per-line processing and print them in `END`, and you have a summary.

```console
$ gawk '$3 > 0 { n++; total += $3 * $2 * 1.25 } END { print n, "people worked overtime. The overtime pay is", total }' staff.txt
3 people worked overtime. The overtime pay is 248.75
```

`n` and `total` are neither declared nor initialized. A gawk variable is treated as 0 when used as a number and as an empty string when used as a string, from the moment it is first used. That is why you can write `n++` and `total += …` directly.

## `BEGIN`: prepare before reading

The action of `BEGIN` runs once, before the first line is read. Use it to print a heading for the output or to set separators.

```console
$ gawk 'BEGIN { OFS = "," } { print $1, $2, $3 }' staff.txt
alice,4.00,10
bob,3.75,0
carol,4.50,22
dave,4.00,0
erin,5.00,12
```

A program that has only `BEGIN` ends without reading any input. It is handy for checking a calculation or showing an environment variable.

```console
$ gawk 'BEGIN { print 2 ^ 10, 7 / 2, int(7 / 2) }'
1024 3.5 3
$ gawk 'BEGIN { print ENVIRON["HOME"] }'
/home/alice
```

With both `BEGIN` and `END`, you can write the heading and the totals in one program.

```console
$ gawk '
  BEGIN { printf "%-6s %6s\n", "name", "pay" }
  { printf "%-6s %6.2f\n", $1, $2 * 40 ; sum += $2 * 40 }
  END { printf "%-6s %6.2f\n", "total", sum }
' staff.txt
name      pay
alice  160.00
bob    150.00
carol  180.00
dave   160.00
erin   200.00
total  850.00
```

The `printf` format is explained in [`print` / `printf`: format the output](../output/printf.md).

## Using the last line in `END`

Inside the action of `END`, the last record that was read is still in `$0`. `NR` is the total number of lines read.

```console
$ gawk 'END { print NR, $0 }' staff.txt
5 erin 5.00 12
```

## Caution: a program with only `BEGIN` does not wait for input

A program that has only `BEGIN` and does not use `getline` or the like ends without waiting for standard input, even if you give it no input file. A program that has even one `END` must read all of its input, so it waits for standard input unless you give it a file.

```console
$ gawk 'BEGIN { print "start" }'
start
$ gawk 'BEGIN { print "start" } END { print NR }' < /dev/null
start
0
```
