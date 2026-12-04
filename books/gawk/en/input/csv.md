# `--csv` / `FPAT` / `FIELDWIDTHS`: read CSV and fixed-width data

Some values in column 2 of `quoted.csv` contain commas or quotation marks. If you split with `-F,`, even commas inside quotation marks create extra columns. To read CSV correctly, use `--csv`.

```console
$ cat quoted.csv
name,note,score
alice,"likes tea, not coffee",80
bob,"said ""hello"" twice",65
carol,plain,92
$ gawk -F, '{ print NF }' quoted.csv
3
4
3
3
$ gawk --csv '{ print NF }' quoted.csv
3
3
3
3
```

## `--csv`: read CSV

With `--csv` (short form `-k`), gawk splits records and fields by the rules of CSV. Commas and newlines inside quotation marks become part of the field. The enclosing quotation marks are removed, and a `""` inside is turned back into `"`.

```console
$ gawk --csv '{ print $2 }' quoted.csv
note
likes tea, not coffee
said "hello" twice
plain
$ printf 'a,"b\nc",d\ne,f,g\n' | gawk --csv '{ print NR ": " NF }'
1: 3
2: 3
```

In the second example, the quoted `b` and `c` with a newline between them form a single field, so there are two records, and each has three fields.

While `--csv` is in effect, the rules of CSV decide how records and fields are split, and the values of `RS` and `FS` are not used. Assigning to `FS` or `FPAT` produces a warning that it has no effect.

```console
$ echo 'a;b' | gawk --csv -F';' '{ print $2 }'
gawk: warning: assignment to FS/FIELDWIDTHS/FPAT has no effect when using --csv
```

Read a table whose separator is not a comma with `-F` or `FPAT`, without `--csv`.

## `FPAT`: specify the shape of a field

`FPAT` specifies, as a regular expression, the shape of a field instead of a separator. A field is either a quoted part or a part that contains no commas.

```console
$ gawk -v FPAT='([^,]+)|("[^"]+")' '{ print $2 }' quoted.csv
note
"likes tea, not coffee"
"said ""hello"" twice"
plain
```

**`FPAT` does not remove the quotation marks.** Unlike `--csv`, it leaves the quotation marks in the field as they are, and a `""` inside stays `""`. If you need to remove the quotation marks, do it afterwards with `gsub()` or the like.

## `FIELDWIDTHS`: cut at character positions

For fixed-width records, give `FIELDWIDTHS` the width of each field, separated by spaces. In `fixed.txt`, the name is 8 characters wide, the department 5, and the age 2.

```console
$ gawk -v FIELDWIDTHS='8 5 2' '{ print $1 "|" $2 "|" $3 }' fixed.txt
alice   |dev  |31
bob     |ops  |45
carol   |dev  |28
```

When the locale is UTF-8, widths are counted in characters.

## Which to use

| Input | What to use |
|---|---|
| Standard CSV with quoted fields | `--csv` |
| A simple table with a fixed separator | `-F` or `FS` |
| Data that a separator cannot cut and only its shape can | `FPAT` |
| A table aligned by character position | `FIELDWIDTHS` |
