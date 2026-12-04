# Range patterns: select from a start line to an end line

In `memo.txt`, the memos you want to extract are written in ranges that run from `BEGIN` to `END`. The range pattern selects "from this line to that line."

```console
$ cat memo.txt
# header
BEGIN
first line
second line
END
tail line
BEGIN
third line
END
```

## `start, end`: bound the range with two conditions

If you write two patterns separated by a comma, gawk selects the lines from the one where the first becomes true to the one where the second becomes true. Both end lines are included. When a range ends, the next one starts from the next line where the first pattern is true.

```console
$ gawk '/BEGIN/,/END/' memo.txt
BEGIN
first line
second line
END
BEGIN
third line
END
```

To exclude the end lines, test for them inside the action.

```console
$ gawk '/BEGIN/,/END/ { if ($0 !~ /BEGIN|END/) print }' memo.txt
first line
second line
third line
```

## Defining a range by line numbers

Both the start and end patterns can be expressions. For line numbers, use `NR`.

```console
$ gawk 'NR == 2, NR == 3 { print NR ": " $0 }' memo.txt
2: BEGIN
3: first line
```

When you pass several files, use `FNR` to define the range by per-file line numbers.

## When the start and end are the same line

If the start pattern and the end pattern are both true on the same line, that single line is the range.

```console
$ gawk '/BEGIN/,/BEGIN/' memo.txt
BEGIN
BEGIN
```

## Caution: without an end, the range runs to the last line

If the end pattern never becomes true, the range continues to the end of the input.

```console
$ gawk '/line/,/nothing-matches/ { n++ } END { print n, "lines selected" }' memo.txt
7 lines selected
```

In this example, `/line/` becomes true on the `first line` line. No later line makes the end condition true, so the whole rest of `memo.txt` is selected.
