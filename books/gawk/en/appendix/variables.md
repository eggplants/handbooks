# Built-in variables

This page lists the variables that gawk uses or sets. The "Set by" column shows whether the program sets the value (program) or gawk sets it (gawk). Where a variable has a link, the linked page explains its behavior in detail.

## Input and output separators

| Variable | Default | Set by | Description |
|---|---|---|---|
| `FS` | A single space | program | The field separator. [`RS` / `FS`: change the record and field separators](../input/separators.md) |
| `RS` | Newline | program | The record separator |
| `RT` | | gawk | The text that actually matched `RS` |
| `OFS` | A single space | program | The string placed between the arguments of `print` |
| `ORS` | Newline | program | The string added at the end of `print` |
| `FIELDWIDTHS` | | program | The widths of fixed-width fields. [`--csv` / `FPAT` / `FIELDWIDTHS`: read CSV and fixed-width data](../input/csv.md) |
| `FPAT` | | program | A regular expression that describes the shape of a field |
| `SUBSEP` | The control character `\034` | program | The string that joins multiple subscripts |

## The input being read

| Variable | Set by | Description |
|---|---|---|
| `NR` | gawk | The running number of the records read |
| `FNR` | gawk | The record number within the current file |
| `NF` | gawk | The number of fields in the current record |
| `FILENAME` | gawk | The name of the file being read |
| `ERRNO` | gawk | A description (a string) of the most recent error |
| `ARGC`, `ARGV` | gawk | The number of command-line arguments, and the array of them. [Shebang and `ARGV`: write a script that takes arguments](../invoke/script.md) |
| `ARGIND` | gawk | The position, in `ARGV`, of the file being read |
| `ENVIRON` | gawk | The array of environment variables |

## Conversions between numbers and strings

| Variable | Default | Description |
|---|---|---|
| `CONVFMT` | `%.6g` | The format used to convert a number to a string. [Strings and numbers: how types and comparisons work](../expr/types.md) |
| `OFMT` | `%.6g` | The format `print` uses to output a number |
| `IGNORECASE` | 0 | If nonzero, regular expressions and string comparisons ignore case |

## Results of `match()`

| Variable | Description |
|---|---|
| `RSTART` | The position of the match. 0 if nothing matched |
| `RLENGTH` | The length of the match. -1 if nothing matched |

## `-M`: arbitrary-precision arithmetic

| Variable | Default | Description |
|---|---|---|
| `PREC` | 53 | The precision of decimals (in bits) |
| `ROUNDMODE` | `N` | The rounding mode |

## `gawk` internals

| Variable | Description |
|---|---|
| `PROCINFO` | An array that holds the gawk version, the default format of `strftime`, the sort order specification (`sorted_in`), and so on |
| `FUNCTAB` | An array whose elements are the names of defined functions |
| `SYMTAB` | An array that gives access to global variables by name string |

```console
$ gawk 'function f() { } BEGIN { x = 3; print ("f" in FUNCTAB), SYMTAB["x"], PROCINFO["version"] }'
1 3 5.4.2
```
