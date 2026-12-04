# `h` / `H` / `g` / `G` / `x`: use the hold space

## `G`: add a blank line after each line

The hold space starts out empty. `G` appends a newline and the contents of the hold space (empty here) to the end of the pattern space. As a result, a blank line follows each line.

```console
$ sed G hello.txt
hello world

hello sed

goodbye world

```

## `x`: swap with the pattern space

`x` swaps the pattern space and the hold space. In the first cycle, the hold space is empty, so an empty line is printed. After that, the previous line is printed.

```console
$ seq 3 | sed -n 'x;p'

1
2
```

## Reverse the order of lines

`1!G;h;$!d` reverses the lines of a file (the same as `tac`). For each line, it works as follows.

1. From line 2 on, `G` appends the hold space (the earlier lines, accumulated in reverse order) after the current line.
2. `h` saves the result in the hold space.
3. Except for the last line, `d` skips printing and goes on to the next line. Only on the last line is the pattern space, which now holds all the accumulated lines, printed.

```console
$ seq 4 | sed '1!G;h;$!d'
4
3
2
1
```

## Join all lines into one line

Use `H` to accumulate every line in the hold space and take them out at the end.

```console
$ seq 4 | sed -n 'H;${x;s/\n/,/g;s/^,//;p}'
1,2,3,4
```

`H` adds a newline first even when the hold space is empty. For this reason, `s/^,//` at the end removes the leading comma. You can also write it with `N`, as on the next page, [`n` / `N` / `D` / `P`: work with multiple lines](multiline.md).
