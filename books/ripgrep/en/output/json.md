# `--json`: output results as JSON Lines

You want to process the output of `rg` with another program. The form that separates the path and the line with `:` becomes ambiguous when the path or the line contains `:`. `--json` prints the results as one JSON object per line (JSON Lines).

```console
$ rg --json TODO README.md
{"type":"begin","data":{"path":{"text":"README.md"}}}
{"type":"match","data":{"path":{"text":"README.md"},"lines":{"text":"TODO: document the server mode.\n"},"line_number":15,"absolute_offset":181,"submatches":[{"match":{"text":"TODO"},"start":0,"end":4}]}}
{"type":"end","data":{"path":{"text":"README.md"},"binary_offset":null,"stats":{"elapsed":{"secs":0,"nanos":33448,"human":"0.000033s"},"searches":1,"searches_with_match":1,"bytes_searched":213,"bytes_printed":259,"matched_lines":1,"matches":1}}}
{"data":{"elapsed_total":{"human":"0.000438s","nanos":437654,"secs":0},"stats":{"bytes_printed":259,"bytes_searched":213,"elapsed":{"human":"0.000033s","nanos":33448,"secs":0},"matched_lines":1,"matches":1,"searches":1,"searches_with_match":1}},"type":"summary"}
```

The output is a sequence of the following five kinds of messages.

| `type` | Meaning |
|---|---|
| `begin` | The search of a file started (only for files that have a match) |
| `match` | A matching line. It includes the path, the line number, the content of the line, and the positions of the matched parts |
| `context` | A line before or after a match (when you specify `-A`, `-B`, or `-C`) |
| `end` | The search of a file finished. It includes the statistics of that file |
| `summary` | The statistics of the whole search. It appears only once, at the end |

The `submatches` of a `match` hold the strings of the matched parts and their byte positions in the line (`start` and `end`).

## Extract with `jq`

Because each line is JSON, you can pull out the parts you need with `jq`.

```console
$ rg --json TODO README.md | jq -c 'select(.type == "match") | .data.lines.text'
"TODO: document the server mode.\n"
```

## `text` and `bytes`

The path and the content of a line are printed as `{"text": "..."}` if they are valid UTF-8, and as `{"bytes": "..."}` (the byte sequence encoded in Base64) if they are not. A line of a Shift_JIS file ends up in the latter form.

```console
$ rg --json 30 legacy/sjis.txt | head -2
{"type":"begin","data":{"path":{"text":"legacy/sjis.txt"}}}
{"type":"match","data":{"path":{"text":"legacy/sjis.txt"},"lines":{"bytes":"g16DQ4OAg0GDRYNngs0zMJViCg=="},"line_number":2,"absolute_offset":23,"submatches":[{"match":{"text":"30"},"start":14,"end":16}]}}
```

## Relationship to other output formats

The official manual says that `--json` cannot be used together with options that change the form of the output, such as `-c`, `--count-matches`, `-l`, `--files-without-match`, and `--files`. When tried with 16.0.0, it did not cause an error, and the option written later on the command line took effect.

```console
$ rg --json -l TODO README.md
README.md
```

`--json` is not affected by the options that adjust the standard output, such as `-o`, `-r`, `--heading`, and `-M`. Line numbers are printed without `-n`. `--stats` is also turned on automatically, so `end` and `summary` contain statistics.
