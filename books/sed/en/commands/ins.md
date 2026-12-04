# `a` / `i` / `c`: add and replace lines

`a` (append) adds a string after the specified line, `i` (insert) adds one before it, and `c` (change) replaces the line itself with another string.

```console
$ seq 3 | sed '2a after'
1
2
after
3
$ seq 3 | sed '2i before'
1
before
2
3
$ seq 3 | sed '2c changed'
1
changed
3
```

The string after `a`, `i`, or `c` is used with the whitespace between it and the command removed. To keep leading whitespace, add `\`.

```console
$ seq 3 | sed '2a\  after'
1
2
  after
3
```

## One-line and multi-line forms

GNU sed lets you write the string on the same line as the command, as in `a text`. POSIX sed defines only the form in which you write a newline after `a\` and put the string on the next line. If you care about portability, use the following form.

```console
$ seq 3 | sed '2i\
inserted'
1
inserted
2
3
```

To add several lines, end each line with a backslash and continue on the next line. On a single line, you can put in a newline with `\n`.

```console
$ seq 3 | sed '2a hello\nworld'
1
2
hello
world
3
```

## Add after the last line

`$a` adds a line at the end of the file.

```console
$ seq 3 | sed '$a end'
1
2
3
end
```

## `c`: with a range, everything is replaced by one string

When the address is a range, `c` prints the string once, at the end of the range. All the lines in the range disappear.

```console
$ seq 4 | sed '2,3c changed'
1
changed
4
```

To replace each line separately, enclose the command in `{ }`.

```console
$ seq 4 | sed '2,3{c changed
}'
1
changed
changed
4
```

## Added lines do not enter the pattern space

The string added by `a` goes into a queue that is printed at the end of the cycle (or when the next line is read). It does not enter the pattern space, so later commands cannot rewrite it.

```console
$ seq 3 | sed -e '2a one' -e 's/^/>/'
>1
>2
one
>3
```

`one` does not get a `>`, and it is printed right after `>2`.

## Inside a block, put `}` on a new line after `a`

The argument of `a` extends to the end of the line, so `sed '/2/{a foo}'` is read as a command that adds the string `foo}`, and it fails with an error that the `{` is not closed (`unmatched '{'`). Inside a block, separate the `}` with a newline or with `-e`.

```console
$ seq 3 | sed '/2/{a foo}'
sed: -e expression #1, char 0: unmatched '{'
$ seq 3 | sed -e '/2/{a foo' -e '}'
1
2
foo
3
```
