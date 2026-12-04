# Basic usage

Everyday use of `gawk` comes down to combining three parts: the condition that selects lines (the pattern), the action applied to the selected lines, and the numbers (`$1`, `$2`, and so on) that split a line into columns and pick them out.

![The action runs on the lines for which the pattern is true. A line is split into columns at whitespace, and `$1` or `$NF` picks one out](../images/basics-anatomy.svg)

A program always has the same form.

```text
pattern { action }
```

The code in the curly braces runs only on the lines that satisfy the condition of the pattern. For code that should run once before the input is read and once after it has been read, use the special patterns `BEGIN` and `END`.
