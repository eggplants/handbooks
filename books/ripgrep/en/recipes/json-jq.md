# Aggregate with `--json` and `jq`

You want to count how many `TODO`s each file has. `rg -c` prints the number of lines per file, but to process pairs of a path and a count in another program, `--json` is easier to handle. `jq` is a command that processes JSON, and you can use it on the output of `rg --json` as it is ([`--json`: output results as JSON Lines](../output/json.md)).

## Matches per file

```console
$ rg --json TODO | jq -r 'select(.type == "end") | [.data.path.text, (.data.stats.matches | tostring)] | join("\t")'
README.md	1
bin/acme-deploy	1
web/app.js	1
src/acme/config.py	1
src/acme/server.py	1
```

A message of type `end` is printed each time the search of a file finishes, and it carries the statistics of that file. `.data.stats.matches` is the number of matches in the file. The output is in the order in which the searches of the files finished, and that order can change, so pass it to `sort` when you want it stable.

## Totals

A message of type `summary` is printed only once, at the end. It holds the total number of matches and the number of files that had a match.

```console
$ rg --json TODO | jq -r 'select(.type == "summary") | .data.stats | "\(.matches) matches in \(.searches_with_match) files"'
5 matches in 5 files
```

## Extract the strings of the matched parts

The `submatches` of a `match` message hold the matched parts. You can pull out just the matched strings without using `-o`.

```console
$ rg --json 'timeout = \d+' acme.toml | jq -r 'select(.type == "match") | .data.submatches[].match.text'
timeout = 120
timeout = 60
timeout = 300
```

## Caution

When you handle the content of lines with `jq`, mind the difference between `text` and `bytes`. A line that is not valid UTF-8 gets a `bytes` key and is encoded in Base64. If you specify `.data.lines.text`, the lines with `bytes` become `null`.
