# Records and fields: work with lines and columns through `$1` and `NF`

`staff.txt` is a table of names, hourly wages, and overtime hours separated by spaces. You want to multiply column 2 by column 3. To do that, you need to know how a line is split into columns.

```console
$ cat staff.txt
alice 4.00 10
bob 3.75 0
carol 4.50 22
dave 4.00 0
erin 5.00 12
```

gawk divides its input into "records" and divides each record into "fields." By default, a newline separates records, and a run of spaces or tabs separates fields. In other words, a record corresponds to a line and a field to a column.

## `$0`, `$1`, and `$NF`

Write `$0` for the whole line, `$1` for column 1, and `$2` for column 2. The number of fields is stored in the built-in variable `NF`, and the last column is available as `$NF`.

```console
$ gawk '{ print $1, $NF }' staff.txt
alice 10
bob 0
carol 22
dave 0
erin 12
$ gawk '{ print NF, $(NF - 1) }' staff.txt
3 4.00
3 3.75
3 4.50
3 4.00
3 5.00
```

An expression can follow the `$`. `$(NF - 1)` is the column before the last. If you write `$NF - 1`, you get an expression that subtracts 1 from the value of `$NF`, so the parentheses are required.

## `NR`: the line number

`NR` holds the running number of the records read so far. Use it to number lines or to skip a header line.

```console
$ gawk '{ print NR ": " $1 }' staff.txt
1: alice
2: bob
3: carol
4: dave
5: erin
$ gawk 'NR >= 2 && NR <= 3' staff.txt
bob 3.75 0
carol 4.50 22
```

## Commas (`,`) and spaces in `print`

When you separate the arguments with a comma, as in `print $1, $2`, the output field separator `OFS` (a single space by default) goes between them. If you leave out the comma and write `print $1 $2`, the two values are joined as they are.

```console
$ gawk 'NR == 1 { print $1, $2; print $1 $2 }' staff.txt
alice 4.00
alice4.00
```

## `-F`: change the separator

`-F` changes the field separator. `members.tsv` is separated by tabs.

```console
$ gawk -F'\t' 'NR > 1 { print $1, $3 }' members.tsv
alice 31
bob 45
carol 28
dave 39
$ gawk -F, 'NR > 1 { print $2, $4 * $5 }' sales.csv
east 1200
west 600
east 900
west 2100
east 240
west 800
```

`-F,` makes a single comma the separator. A CSV file like `quoted.csv`, where quoted fields contain commas, cannot be split correctly this way. For such files, use `--csv`. It is explained in [`--csv` / `FPAT` / `FIELDWIDTHS`: read CSV and fixed-width data](../input/csv.md).
