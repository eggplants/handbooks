# Introduction

You want only the URLs that returned a 404 from an access log. `grep 404` also picks up lines where the response size is 1404 bytes. `cut` cannot split the columns either: the log mixes spaces and quotation marks as separators, so no single character cuts it apart.

awk is the tool for jobs like this. In a single line, it splits each line into columns, selects lines by the value of one column, and calculates with another column of the selected lines.

![awk reads lines, runs an action only on the lines that match a condition, and prints the result](images/overview.svg)

```console
$ gawk '$9 == 404 { print $7 }' access.log
/missing.html
```

gawk is the GNU implementation of awk. The awk language is small. On top of it, gawk adds regular expressions, associative arrays, string functions, and pipes to other commands, so you can write everything from a shell one-liner to a script of several hundred lines in the same language.

This book does not arrange gawk's features in the order of its grammar. It explains them by what you want to do, such as "read a CSV file" or "rewrite a file."

## Audience

This book is for readers who have run commands in a shell and joined them with pipes. You need only a little programming experience: you should know what a variable and an `if` are. Part 2 explains regular expressions from the basics, in [Regular expressions: select lines by pattern](pattern/regexp.md).

## Version

The explanations and examples in this book are based on gawk 5.4.2, released on November 16, 2026. Check your version with `gawk --version`.

The examples were run on gawk 5.4.2 built from source on Linux. The build used the default configuration plus arbitrary-precision arithmetic (GMP and MPFR), with only internationalization (gettext) disabled, so every message appears in English. The time zone in the date and time examples is Asia/Tokyo.

## Conventions

Command lines start with `$` to set them apart from their output. The examples use the login name `alice` and the home directory `/home/alice`.

```console
$ gawk --version | head -2
GNU Awk 5.4.2, API 4.1, PMA Avon 8-g1, (GNU MPFR 4.2.2, GNU MP 6.3.0)
Copyright (C) 1989, 1991-2026 Free Software Foundation.
```

Pass an awk program in single quotes so that the shell does not interpret it. The examples in this book do so unless noted otherwise.

## Example files

The examples were run in a directory that holds the files below. All of them are fictional data made for this book, and the IP addresses come from the ranges reserved for documentation (`192.0.2.0/24` and `198.51.100.0/24`).

| File | Contents |
|---|---|
| `access.log` | Web server access log (8 lines) |
| `sales.csv` | Sales CSV with a header (1 header line and 6 data lines) |
| `staff.txt` | Space-separated table of name, hourly wage, and overtime hours |
| `words.txt` | A short English text (3 lines) |
| `matrix.txt` | A table of numbers, 2 rows by 3 columns |
| `members.tsv` | Tab-separated list of members |
| `quoted.csv` | CSV with quoted fields |
| `fixed.txt` | Table whose fields are split at fixed column positions |
| `memo.txt` | Memo with ranges that run from `BEGIN` to `END` |
| `dup.txt` | Fruit names with duplicates |

## Reading this book

For everyday work, [Basic usage](basics/README.md) in Part 1 is all you need. You can look things up in Part 2 as the need arises. To read a CSV file, see [`--csv` / `FPAT` / `FIELDWIDTHS`: read CSV and fixed-width data](input/csv.md). The associative arrays used in summaries are in the [Arrays](array/README.md) chapter, and to rewrite a file in place, read [`-i inplace`: edit files in place](ext/inplace.md). Part 3 collects practical examples of summarizing logs and CSV files.

The official manual is at <https://www.gnu.org/software/gawk/manual/gawk.html>, and <http://awklang.org/> collects resources about awk.
