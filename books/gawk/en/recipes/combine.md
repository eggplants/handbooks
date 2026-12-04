# Combining `gawk` with other commands

You can use gawk in the middle of a pipeline, too. It can tidy up the output of other commands, or hand its own output to another command.

## Combining with `jq`

Reading JSON directly with gawk is hard. Convert it to TSV with `jq`, then summarize with gawk. `jq` is a command that extracts and formats JSON, and `@tsv` produces tab-separated lines.

```console
$ cat > scores.json <<'EOF'
[{"name":"alice","score":80},{"name":"bob","score":65},{"name":"carol","score":92}]
EOF
$ jq -r '.[] | [.name, .score] | @tsv' scores.json | gawk -F'\t' '{ sum += $2; if ($2 > max) { max = $2; who = $1 } } END { print "avg", sum / NR, "max", who }'
avg 79 max carol
```

## Combining with `sort`

gawk has `PROCINFO["sorted_in"]` for sorting, but for jobs such as sorting by a given column in numeric order, handing the output to `sort` is shorter. You can also put a heading at the top of the output and pass only the rest to `sort`.

```console
$ gawk -F, 'NR > 1 { s[$2] += $4 * $5 } END { for (r in s) print s[r], r }' sales.csv | sort -rn
3500 west
2340 east
```

To sort while keeping the heading, call `sort` from inside `gawk`.

```console
$ gawk -F, 'BEGIN { print "total region" } NR > 1 { s[$2] += $4 * $5 } END { for (r in s) print s[r], r | "sort -rn" }' sales.csv
total region
3500 west
2340 east
```

## Passing to `xargs`

Build command arguments from the lines selected by a condition and pass them on.

```console
$ gawk '$3 == 0 { print $1 }' staff.txt | xargs -n 1 echo "no overtime:"
no overtime: bob
no overtime: dave
```

## Passing shell variables

Pass a shell variable to gawk with `-v`. Do not expand it directly inside the single quotes.

```console
$ limit=4.2; gawk -v limit="$limit" '$2 >= limit { print $1 }' staff.txt
carol
erin
```

If you embed a shell variable directly in the program, the program breaks when the value contains a quotation mark. With `-v`, the value is passed only as a variable and never becomes part of the program.
