# Ranges

Joining two addresses with a comma selects "from the start line to the end line".

```console
$ sed -n '2,4p' fruits.txt
banana
cherry
date
$ sed -n '/banana/,/date/p' fruits.txt
banana
cherry
date
```

The range starts when a line matches the start address. It ends at the line that matches the end address, and that end line is part of the range.

## The end address is checked starting from the line after the start

When the end address is a regular expression, sed does not check the end condition on the start line itself. It starts checking from the next line.

```console
$ printf 'a\nx\nb\na\ny\nb\n' | sed -n '/a/,/b/p'
a
x
b
a
y
b
$ printf 'a\na\nb\nc\n' | sed -n '/a/,/a/p'
a
a
```

In the second example, `/a/,/a/` started at the `a` on line 1 and ended at the `a` on line 2. The `a` on line 1 does not count as the end of its own range.

When the end address is a line number that is less than or equal to the start line, the range is just the one start line.

```console
$ seq 5 | sed -n '4,2p'
4
$ seq 5 | sed -n '/2/,1p'
2
```

## If the end is never found, the range runs to the last line

If the input ends without a line that matches the end address, the range continues to the last line.

```console
$ seq 5 | sed -n '/3/,/nomatch/p'
3
4
5
```

## A range can start any number of times

After a range ends, a new range starts whenever another line matches the start address. In the earlier `/a/,/b/` example, both the range from line 1 and the range from line 4 were printed.

## `addr,+N`: N lines from the start

This selects the start line and the N lines that follow it.

```console
$ seq 10 | sed -n '/3/,+2p'
3
4
5
```

## `addr,~N`: up to a multiple of N

`addr,~N` selects from the start line up to the first line whose line number is a multiple of N.

```console
$ seq 7 | sed -n '2,~3p'
2
3
```

If the start line's number is already a multiple of N, the range extends to the next multiple.

```console
$ seq 7 | sed -n '3,~3p'
3
4
5
6
```

## `0,/regexp/`: include the first line in the end check

Line numbers start from 1, so the range `1,/regexp/` starts at line 1 and ends at the first match from line 2 onward. Even if line 1 matches the regular expression, that does not necessarily end the range. Writing `0,/regexp/` lets line 1 be checked for the end as well, so the range always ends at the first match.

```console
$ printf 'a\nb\na\n' | sed '0,/a/s/a/X/'
X
b
a
$ printf 'a\nb\na\n' | sed '1,/a/s/a/X/'
X
b
X
```

You can use it to substitute only the first match. Only a regular expression can be the end of `0,/regexp/`. A line number, or a form such as `0,2`, causes an error.

```console
$ seq 3 | sed '0,2p'
sed: -e expression #1, char 4: invalid usage of line address 0
```
