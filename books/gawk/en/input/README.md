# Input: records and fields

When `gawk` reads input, it first decides where one item ends, and then where the columns inside that item are split. The variable that controls the first decision is `RS`, and the one that controls the second is `FS`. By default, gawk ends an item at a newline and splits columns at whitespace, so the input reads as a table of lines and columns.

![The input is first cut into records by `RS`, then into fields by `FS`](../images/rs-fs.svg)

Change how these two stages cut, and the same `$1` and `$2` work on a CSV file with embedded newlines, on memos separated by blank lines, and on a table aligned by character position.
