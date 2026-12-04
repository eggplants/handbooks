# `getline`: read input from inside the program

Apart from the normal flow of reading input, you sometimes want to read a line from another file, or the output of a command, in the middle of a program. For example, you might read a configuration file in `BEGIN` or capture the output of `date` into a variable. `getline` makes this possible.

![The form of `getline` depends on where it reads from (a file, a command, or the usual input) and where the result goes (`$0` or a variable)](../images/getline.svg)

## Forms, and what changes

| Syntax | Source | Where the result goes | Also updated |
|---|---|---|---|
| `getline` | The input being read now | `$0` | `NF`, `NR`, `FNR` |
| `getline var` | The input being read now | A variable | `NR`, `FNR` |
| `getline < "file"` | A file | `$0` | `NF` |
| `getline var < "file"` | A file | A variable | None |
| <code>"command" &#124; getline</code> | Output of a command | `$0` | `NF` |
| <code>"command" &#124; getline var</code> | Output of a command | A variable | None |

`getline` returns 1 on success, 0 at the end of the file, and -1 on error. In every form, the text that matched the separator goes into `RT`.

```console
$ gawk 'NR == 1 { getline; print "after getline:", $0, NR }' staff.txt
after getline: bob 3.75 0 2
$ gawk 'NR == 1 { getline x; print "x=" x ", $0=" $0, NR }' staff.txt
x=bob 3.75 0, $0=alice 4.00 10 2
```

## Reading a whole file

To read another file to the end, repeat until `getline` returns 0. The test needs parentheses.

```console
$ gawk 'BEGIN { while ((getline line < "staff.txt") > 0) n++; print n }'
5
```

```console
$ gawk 'BEGIN { print (getline line < "nofile.txt") }'
-1
```

**Writing `while (getline line < "staff.txt")` loops forever when the file does not exist.** Reading a nonexistent file makes `getline` return -1, and -1 counts as true. Always compare with `> 0`.

## Reading the output of a command

`command | getline` runs the command in a shell and reads its output one line at a time.

```console
$ gawk 'BEGIN { "date +%Y" | getline year; print year }'
2026
```

If you read twice with the same command string, the second read continues where the first stopped. To run the command again from the start, close it with `close()`.

```console
$ gawk 'BEGIN { cmd = "echo hi; echo there"; cmd | getline a; cmd | getline b; print a, b; close(cmd) }'
hi there
```
